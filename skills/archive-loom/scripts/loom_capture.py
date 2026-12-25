"""Caption request guard at yt-dlp's selection boundary; no network at import.

Preserve upstream signed URLs intact. Select one actual original-language track,
not every matching display label. A redacted receipt precedes any caption I/O.
"""
from __future__ import annotations
import hashlib
import re
import sys
from urllib.parse import parse_qs, urlsplit

POLICY = 'one-original-caption-v1'


def language_matches(tag, selectors):
    aliases = (tag, tag.removesuffix('-orig'))
    include = [x for x in selectors if not x.startswith('-')] or ['all']
    exclude = [x[1:] for x in selectors if x.startswith('-')] + ['live_chat']
    matches = lambda patterns: any(p == 'all' or any(re.fullmatch(p, a, re.I) for a in aliases) for p in patterns)
    return matches(include) and not matches(exclude)


def safe_tag(value):
    return value if isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value) else None


def select_original(normal, automatic, selectors, youtube=False):
    candidates = []
    rejected = {}
    for origin, tracks in (('platform_caption', normal or {}), ('platform_automatic', automatic or {})):
        for tag, formats in tracks.items():
            if not safe_tag(tag) or not language_matches(tag, selectors):
                continue
            accepted = []
            for fmt in formats:
                url = fmt.get('url', '')
                parsed = urlsplit(url)
                query = parse_qs(parsed.query, keep_blank_values=True)
                reason = None
                source = query.get('lang', [None])[0]
                if 'tlang' in query:
                    reason = 'translation_url'
                elif youtube:
                    if parsed.scheme != 'https' or parsed.hostname not in ('www.youtube.com', 'youtube.com') or parsed.path != '/api/timedtext':
                        reason = 'unverified_caption_endpoint'
                    elif len(query.get('lang', [])) != 1 or not safe_tag(source):
                        reason = 'missing_source_language'
                    elif source.casefold() != tag.removesuffix('-orig').casefold():
                        reason = 'label_source_language_mismatch'
                if reason:
                    rejected[reason] = rejected.get(reason, 0) + 1
                else:
                    accepted.append(fmt)
            if accepted:
                # Human captions first, then the explicit original alias. Selector
                # order chooses between requested languages, not extra downloads.
                rank = next((i for i, p in enumerate(selectors) if not p.startswith('-') and language_matches(tag, [p])), len(selectors))
                candidates.append(((origin != 'platform_caption', not tag.endswith('-orig'), rank, tag), tag, accepted, origin))
    receipt = {'schema': 'archive-loom/caption-request-v1', 'policy': POLICY,
               'requested_languages': selectors, 'provider': 'youtube' if youtube else 'other',
               'eligible_tracks': len(candidates), 'rejected_formats': rejected,
               'status': 'no_matching_original', 'selected': None}
    if not candidates:
        return None, receipt
    _, tag, formats, origin = min(candidates, key=lambda candidate: candidate[0])
    receipt['status'] = 'selected'
    receipt['selected'] = {'tag': tag, 'origin': origin}
    return (tag, formats), receipt


def guarded_downloader(base):
    class GuardedDownloader(base):
        def _write_subtitles(self, info_dict, filename):
            # Both upstream's temporary and final lookup must use this attempt's
            # caption directory: an older translated `source.en.vtt` is not proof
            # of the newly selected original URL. Media resumption stays intact.
            filename = self.prepare_filename(info_dict, 'subtitle')
            if not filename or not self._ensure_dir_exists(filename):
                return None
            return super()._write_subtitles(info_dict, filename)

        def process_subtitles(self, video_id, normal_subtitles, automatic_captions):
            selected, receipt = select_original(
                normal_subtitles if self.params.get('writesubtitles') else {},
                automatic_captions if self.params.get('writeautomaticsub') else {},
                self.params.get('subtitleslangs') or ['en'], self.loom_youtube)
            result = {}
            if selected:
                tag, formats = selected
                previous = self.params.get('subtitleslangs')
                try:
                    self.params['subtitleslangs'] = [re.escape(tag)]
                    manual = receipt['selected']['origin'] == 'platform_caption'
                    result = super().process_subtitles(video_id, {tag: formats} if manual else {}, {} if manual else {tag: formats}) or {}
                finally:
                    self.params['subtitleslangs'] = previous
                if tag in result:
                    fmt = result[tag]
                    url = fmt.get('url', '')
                    query = parse_qs(urlsplit(url).query, keep_blank_values=True)
                    receipt['selected'].update(
                        source_language=safe_tag(query.get('lang', [None])[0]),
                        translated=False if self.loom_youtube else None, format=safe_tag(fmt.get('ext')),
                        url_sha256=hashlib.sha256(url.encode()).hexdigest())
                else:
                    receipt.update(status='no_usable_format', selected=None)
            from loom_media import json_write
            json_write(self.loom_report, receipt)
            return result
    return GuardedDownloader


def main(argv=None):
    # Keep all extraction, signing, format selection, pacing and file handling in
    # the installed downloader. This wrapper changes only caption selection.
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) < 2 or args[0] != '--loom-request-report':
        raise SystemExit('ERROR: missing caption request report destination')
    report, args = args[1], args[2:]
    from runtime_safety import check_decoders
    check_decoders()
    import yt_dlp
    from yt_dlp.utils import DownloadError
    parser, opts, urls, params = yt_dlp.parse_options(args)
    parser.destroy()
    if len(urls) != 1:
        raise SystemExit('ERROR: capture requires exactly one source URL')
    cls = guarded_downloader(yt_dlp.YoutubeDL)
    try:
        with cls(params) as downloader:
            downloader.loom_report = report
            downloader.loom_youtube = urlsplit(urls[0]).hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be')
            return downloader.download(urls)
    except DownloadError:
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
