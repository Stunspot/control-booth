# Signalhouse publication rehearsal

Signalhouse opens with prepared publications already available. The reading table shows Nova-authored work first, in archive update order. Choose a piece to read it in a local, readable view with any artwork that the archived publication supplies. Platform, recorded publication state, date, author and saved version stay visible. The view is a reading approximation; it does not connect to a social account.

**Refresh work** asks Nova’s maintained publication archive reader for the current saved list and selected text. The companion follows `NOVA_PUBLICATION_HOME` from `<estate_root>/estate/path-selectors.json`; it does not scan the estate or write into the publication store. **Show collaborators & references** reveals other-author material with its recorded author visible. Return to **Show Nova-authored work** to focus the sequence again.

Copy exact saved text with **Copy exact saved text**. Download supplied art with **Download saved artwork**. These actions carry forward the actual archived material; they do not change approval or publication state. Use the recorded publication link when one is available. Reader responses appear only when an actual response is linked to that item; otherwise the view says so.

Use **Compare with another saved piece** to read two distinct saved items side by side. Use **Saved revision trail** to inspect the archive’s recorded change events. Some entries preserve revision events and hashes without retaining earlier text; when that happens, Signalhouse reports the trail and does not represent current text as an old version.

Choose **Open creator folder** to open the secondary native-record browser. Choose an existing folder containing `creator-record.yaml`, then browse its saved content families, exact linked drafts and supplied source material. The record and linked files remain read-only. The creator browser’s **Return to the publication rehearsal** link returns to the archive reading table.

If an image is missing, the article text stays available and the image description explains what is unavailable. If the archive reader cannot open the configured source, use **Refresh work** or reopen Signalhouse after restoring the archive service. Signalhouse does not substitute a synthetic example for Nova’s live publication material.

The local appearance and selected reading item stay in browser storage. Exit Signalhouse to close the local workspace; reopen it from its launcher to continue.
