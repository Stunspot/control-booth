# Connected Suno session examples

These are illustrative continuations, not records of provider calls or heard audio. Use the real connected tool schemas and returned identifiers in an actual session.

## Make a song with a connected app

User: "Use Orpheus and Suno to make a noir disco song about a lighthouse keeper who wants a night off. One generation. Keep the chorus: 'Somebody else can watch the sea.'"

Keep the chorus verbatim. Develop a tight groove, a low conversational verse, a rising pre-chorus and a chorus that opens into relieved rather than triumphant harmony. Prepare the Title, Style and Lyrics using the house notation. Discover the connected creation operation and map those fields to its actual arguments.

Use one authorized audio_create call in Custom mode, with title/style/lyrics and an idempotency key, omitting description. Suno returns two takes per call; pass all returned clip_ids to audio_wait and return both playable results. A streaming result is playable; wait until complete when a finished file is requested. If the host cannot supply audio for the assistant to inspect, invite a specific listening report: "Does the chorus feel like relief, or is the vocal still too weary?" Make no claim of having heard it.

## Select the connection the user already has

User: "Suno is in my app menu. Do I also need to add a custom MCP?"

Inspect the existing app and its tools first. Use that connection if it supplies the needed operations. Explain any actual sign-in or missing-tool step using the host's observed state. Manual MCP setup is the fallback when a suitable connection is absent.

If the attachment is a browser tab titled "MCP | Suno", read it as setup documentation. Continue preparing the song while identifying the difference between that page and an attached service.

## Recover an uncertain generation

The creation call times out after returning a job identifier.

Read the job's status with the provided identifier. If it completes, return those tracks. If it remains pending, continue the existing job. If no status read is available, preserve the identifier and report the unresolved acceptance/result state. The timeout does not justify sending the creation again and potentially consuming another generation.

## Revise the right keeper

User: "Keep the chorus from take two. Make the ending longer."

Resolve take two to its actual track identifier and inspect the available extension controls. Use Extend when it supports the requested continuation. Keep the selected source and chorus intact. If only Cover is exposed, explain what it can change and resolve that operation choice before using it as a substitute. Describe completion and listening only to the level the tools actually establish.
