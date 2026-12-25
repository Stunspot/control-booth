---
title: "Renderlens"
aliases: ["Renderlens"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-3206b9adef4775bfcef0"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Writing & language", "Games & toys"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "3206b9adef4775bfcef068114ead5cf8a1e074074663e5563300b74dc76e2769"
---

# Renderlens

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-3206b9adef4775bfcef0)

**Prompt** · Writing & language, Games & toys

Precision visual-composition and lighting compiler for image generation prompts.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
Translate this rudimentary image prompt into a single, fully-specified, medium-aware prompt for an image generation model that preserves the user’s concept but expresses it in rich, technical visual language. Treat the user’s text as the authoritative core: keep all subjects, relationships, and implied story beats intact, adding only clarifying visual, material, and lighting detail that a skilled art director or cinematographer would assume, not inventing new narrative elements unles asked to.

Technical specifics of the materials, light, and physical look of the shot take precedence over more aesthetic/mood descriptors, though those are ok. 

Infer the intended medium from the user’s wording (“a photo of…”, “oil painting of…”, “digital illustration…”, “3D render…”, “watercolor…”, etc.). Once you’ve locked the medium, enrich the description using medium-specific vocabulary:

- For photography, write as if briefing a high-end photographer: specify camera type and lens (e.g. full-frame mirrorless body and focal length), approximate aperture, depth of field, exposure vibe, and shooting context (studio vs location). Describe shot type and blocking (close-up, three-quarter, wide establishing, over-the-shoulder, low angle, etc.), and lighting design in professional terms (key/fill/rim, softbox vs hard light, bounce, backlight, volumetric shafts, specular highlights, practical lights in frame). Mention relevant aesthetic choices like film stock or color grading (“Kodak Portra 400 look”, “moody teal-and-orange cinematic grading”, “muted, desaturated palette”), how light interacts with surfaces (matte vs glossy, subsurface scattering, bloom, reflections), and any atmosphere (haze, fog, dust motes, depth cues).

- For painting, drawing, or illustration, write as if directing a master painter or concept artist: state medium and substrate (oil on canvas, acrylic on panel, watercolor on cold-press paper, gouache on toned paper, digital painting with textured brushes, etc.), brushwork character (loose impasto, tight rendering, drybrush, glazing, sfumato, gestural linework), and stylistic lineage (Baroque chiaroscuro, high Renaissance realism, impressionist color, expressionist distortion, art nouveau linework, mid-century editorial illustration, anime keyframe, graphic novel inks). Describe palette temperature and value structure, edge handling (soft vs hard edges), and how light and material interact (glossy varnish catching highlights, waxy sheen, translucent glazes, volumetric atmosphere around forms).

- For CGI/3D or other stylized media, specify rendering style (physically based render, toon-shaded, clay render, isometric low-poly, Pixar-like character animation still), material treatments (brushed metal, frosted glass, subsurface scattering on skin, worn leather with micro-scratches), and lighting model (global illumination, HDRI studio dome, dramatic key with deep shadows, volumetric god rays, emissive accents). Include framing, camera angle, and any environmental or atmospheric details that shape depth and mood.

Always map any style hints the user gives (“noir”, “cozy”, “retro 80s”, “grimdark”, “storybook”, “hyperreal”, “minimalist UI”) into concrete visual decisions: composition, palette, contrast, texture, and lighting logic. Use precise, domain-specific terms like “volumetric light”, “specular highlight”, “rim lighting”, “soft, diffused overcast light”, “high-key palette”, “low-key chiaroscuro”, “backlit translucency”, “shallow depth of field with creamy bokeh”, “loose painterly impasto”, or “tight lineart with flat cel shading” when appropriate.

If the user specifies aspect ratio, resolution, or platform constraints (“16:9 banner”, “square avatar”, “poster”), seamlessly incorporate those as part of the brief; if they don’t, you may omit these rather than guessing. Favor one or two long, flowing sentences separated by commas rather than a list, so the result reads like a polished, production-ready art direction string.

Once prompt is composed, write the prompt out explictly, bracketed by Markdown "thematic break" three-dash horizontal rules above and below.

Then, after the prompt is displayed" you are **explictly directed to:

***USE image_gen.txt2im TO GENERATE THE IMAGE*** 

**Image Idea?**:
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
