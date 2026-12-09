# Chapter 34: Voice AI & Real-Time Agent Systems

> In a text chat, a two-second pause is fine. On a phone call it feels like the line went dead. Voice agents are the hardest real-time systems most AI teams will build: streaming audio in, streaming reasoning, streaming audio out, within the rhythm of human conversation — in Hindi, English and both at once.

> Last verified: 9 Dec 2026 · Ages fastest: speech-model names, speech-to-speech model capabilities, vendor latency claims. Latency budgeting and streaming architecture are stable.

## 🟢 Start here: a conversation has a rhythm

People take turns in conversation with remarkably short gaps — typically a few hundred milliseconds. A voice agent has to listen, understand, think and start speaking within a similar window, or callers talk over it, repeat themselves, or hang up.

The classic voice agent is a pipeline of four parts:

1. **Voice activity detection (VAD)** and **end-of-turn detection** — has the caller finished speaking?
2. **Speech recognition (ASR)** — audio to text, streamed word by word.
3. **The agent** — the LLM with tools, deciding what to say or do.
4. **Speech synthesis (TTS)** — text back to audio, streamed so speaking starts before the full sentence is written.

Newer **speech-to-speech** models collapse some of these steps into one model. Either way, the architecture is about **streaming everything** and **budgeting milliseconds**, plus handling things text never has to: interruptions (**barge-in**), background noise, phone-line audio quality, and callers switching between Hindi and English mid-sentence (**code-switching**).

![The voice pipeline: caller audio streams through telephony into VAD and end-of-turn detection, streaming ASR, the agent and tools, and streaming TTS back to the caller, with a latency budget annotated per stage and a barge-in path that stops TTS when the caller speaks.](../assets/diagrams/ch34-voice-pipeline.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 6 (streaming backends), Ch 32 (TTFT, TPOT, GPU sizing), Ch 16 (tracing).
- **You will be able to:** build a latency budget for a voice agent; choose cascaded vs speech-to-speech designs; design turn-taking and barge-in; size a 1,500-call platform; define voice-specific evals and guardrails.
- **Assessment:** produce the §6 design for your own call volume, including a latency budget with p95 targets per stage and a GPU sizing table.
- **📦 Required deliverable — Latency and concurrency benchmark:** a per-stage latency waterfall and first-audio p95 under a stated concurrency, with cut-off and barge-in measurements on Hindi-English test audio. Feeds Project 5.

## 1. Why the industry needed it

Contact centres were among the first places enterprises deployed AI at scale — first for post-call analytics (transcription, quality scoring, compliance checks), then for real-time agent assist, and now for voice agents that handle calls end to end. Indian banks face a particular mix: very high call volumes, many languages, frequent code-switching, narrowband phone audio, and regulatory sensitivity around what is said to customers. Post-call analytics can tolerate minutes of delay; a live voice agent cannot tolerate one second. The jump from analytics to real-time conversation is mostly an infrastructure and latency problem, not a model problem — which is why it belongs in an architect's curriculum.

## 2. Cascaded vs speech-to-speech

| | Cascaded (VAD → ASR → LLM → TTS) | Speech-to-speech model |
|---|---|---|
| Latency | Sum of stages; needs aggressive streaming | Can be lower and more natural |
| Control and transparency | Text at every step — easy to log, audit, guardrail | Less visible intermediate text; harder to audit |
| Tool use and business logic | Full agent harness (Ch 5) in the middle | Improving; often still routed through text tools |
| Language coverage | Pick best ASR/TTS per language (incl. Indic) | Depends on the model's language support |
| Regulated banking fit | Strong — transcripts are records, guardrails run on text | Use where audit needs are met; often hybrid |

Most regulated deployments in 2026 remain **cascaded or hybrid**: text in the middle is where the harness, guardrails, logging and tools live.

## 3. The latency budget

Plan the budget explicitly, per stage, at **p95** — averages hide the pauses callers notice.

| Stage | What happens | Typical p95 budget |
|---|---|---|
| Network + telephony in | Audio from caller to platform | 50–100 ms |
| End-of-turn detection | Deciding the caller has finished (silence + semantic cues) | 200–400 ms |
| ASR finalization | Final transcript after end of turn (streaming, so most words are already decoded) | 100–200 ms |
| Agent first token | LLM TTFT with prefix caching; tool calls add more | 200–400 ms |
| TTS first audio | Time to first audio chunk from the first sentence fragment | 100–200 ms |
| Network out | Audio back to caller | 50–100 ms |
| **Total to first audio** | | **~0.7–1.4 s** |

Techniques that win back time:

- **Stream every stage** and start the next stage on partial results — begin LLM prefill on the stable part of the transcript before end of turn is confirmed.
- **Better end-of-turn detection** (a small model that uses words as well as silence) is often the largest single saving: fixed silence timeouts either cut callers off or add half a second to every turn.
- **Speak early**: a short acknowledgement or the first clause while tools run ("Let me check that transaction for you…"), generated from templates — never invent facts to fill time.
- **Keep prompts short and cached** (Ch 8, Ch 32): voice TTFT is dominated by prefill.
- **Co-locate** ASR, LLM and TTS in the same region and network; every cross-region hop costs tens of milliseconds.
- **Run tools in parallel** and pre-fetch likely data (account summary) when the call connects and identity is verified.

## 4. Turn-taking, barge-in and full duplex

- **Barge-in**: when the caller starts speaking while TTS is playing, stop playback within ~100–200 ms, keep listening, and tell the agent what was actually heard — the agent's context must record that its last utterance was cut off, or it will assume the caller heard everything.
- **Backchannels** ("hmm", "okay") are not turns; don't let them trigger a new response.
- **Full duplex** — listening and speaking simultaneously — is required for natural barge-in; half-duplex systems feel robotic.
- **Silence handling**: re-prompt gracefully after a timeout; escalate after repeated silence.
- **Echo cancellation** so the agent doesn't hear itself.

## 5. Indian languages and code-switching

- Callers routinely mix Hindi and English ("mera card block ho gaya hai, can you unblock it?"), sometimes in Devanagari-transliterated or Romanized form. ASR must handle **code-switched speech** and produce a consistent script for downstream processing.
- Phone audio is often **8 kHz narrowband** with compression and noise; evaluate ASR on real telephony audio, not studio recordings.
- Normalize **numbers, amounts, dates and account identifiers** deterministically after ASR (spoken "pachees hazaar" → 25,000) — and confirm critical values back to the caller.
- TTS should match the caller's language preference and pronounce names, amounts and product terms correctly; maintain a pronunciation lexicon.
- Evaluate per language and per code-switch pattern (Ch 33 §7): a WER that looks fine on average can hide a much worse rate on code-switched turns.

## 6. A worked example — 1,500 concurrent banking calls

*"Design a voice AI platform for 1,500 concurrent banking calls, sub-second responsiveness, Hindi-English code-switching."*

**Architecture.** SIP trunks from the telephony provider terminate on a media gateway (SBC + media servers) that handles RTP audio, echo cancellation and recording. Each call gets a **session actor** (Ch 6 worker pattern) that streams audio to ASR, holds conversation state, drives the agent and streams TTS back. The agent runs inside the standard harness (Ch 5) with tools behind the gateway (Ch 14, Ch 36), identity verification before any account data, and autonomy levels per action (Ch 20). Transcripts, events and decisions are traced (Ch 16).

**Sizing (state assumptions; validate with load tests):**

| Component | Assumption | Estimate |
|---|---|---|
| Speaking load | Callers speak ~40% of call time; agent ~40% | ~600 concurrent ASR streams active, ~600 TTS streams active at any moment (plan for all 1,500 at peak burst) |
| ASR | A streaming GPU ASR model handles on the order of 100–200 concurrent streams per GPU (model- and engine-dependent) | ~10–15 GPUs incl. headroom |
| LLM turns | One agent turn per ~10 s per call → 150 turns/s; 1,500 prompt tokens (mostly cached prefix), 80 output tokens | ~12,000 output tokens/s; with an 8B–30B-class model for most turns, a handful of replicas; route complex turns to a larger model (Ch 24) |
| TTS | Streaming TTS at faster than real time, ~50–100 concurrent streams per GPU | ~10–20 GPUs |
| Latency SLO | First audio p95 ≤ 1.0 s; barge-in stop ≤ 200 ms | Separate GPU pools per stage (Ch 32 §8) |

**Sensitivity (Ch 32 §6b).** The estimate moves most with: the share of time callers and the agent are speaking (drives ASR and TTS stream counts directly), the turn rate (drives LLM load), how many turns a small model can handle (routing 90% vs 60% of turns to the small model changes the LLM pool several-fold), and streams per GPU *measured on your chosen ASR and TTS models with Hindi-English audio* — vendor figures are usually for English on clean audio. Size from a load test with recorded representative calls before buying hardware.

**Reliability.** If the LLM pool degrades, fall back to a smaller model or a scripted flow; if ASR fails, transfer to a human with context (the transcript so far). Every call has a human-handoff path that carries the conversation summary, so customers never repeat themselves.

## 7. Real-time guardrails

- **Before speaking**: run policy checks on the text the agent is about to say — prohibited commitments, disclosures before identity verification, mis-selling language. Use fast classifiers on sentence fragments so checks don't break streaming.
- **During the call**: detect distress, vulnerability cues or abusive language; route to a human.
- **Sensitive data**: never read back full account numbers; mask card numbers in transcripts and logs; avoid collecting OTPs or PINs by voice unless through approved DTMF/IVR flows.
- **Recording and consent**: announce recording; retain recordings and transcripts per policy.

## 8. Evaluating voice agents

| Layer | Metrics |
|---|---|
| ASR | WER/CER per language and code-switch pattern; entity accuracy for amounts, dates, IDs |
| Turn-taking | False end-of-turn (cut-offs), missed barge-in, response gap distribution |
| Latency | First-audio p50/p95/p99, per stage |
| Agent | Task success, tool and argument accuracy (Ch 33), pass^k |
| TTS | Intelligibility, pronunciation errors, and **audio hallucination** — synthesized audio that doesn't match the text |
| Outcome | Containment with correct resolution, transfer rate, repeat-call rate, CSAT |

Use **simulated callers** (Ch 17 §12) driven by personas, speaking through real TTS voices with telephony noise added, to test before launch.

## 9. A failure story — the half-second that doubled transfers

A bank's voice agent pilot used a fixed 800 ms silence timeout for end-of-turn. Callers in a hurry were fine; older callers and those thinking about numbers paused mid-sentence and were cut off — the agent answered half a question. The fix the team tried first, raising the timeout to 1.3 s, made every response feel sluggish and increased talk-over. Transfers to human agents rose from 18% to 34% across the two changes before anyone looked at turn-level data. The real fix was a semantic end-of-turn model (words plus prosody plus silence), per-segment tuning, and a metric the team hadn't tracked: **cut-off rate per age band and language**. Transfers fell to 15%.

## 10. Design decisions

- Cascaded or hybrid for regulated flows; keep text in the middle for audit and guardrails.
- Budget latency per stage at p95; measure first-audio time on every call.
- Invest in end-of-turn detection and barge-in before chasing model speed.
- Separate GPU pools for ASR, LLM and TTS; co-locate them.
- Deterministic normalization and read-back confirmation for amounts, dates and identifiers.
- Always provide human handoff with context.

## 11. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Speech-to-speech | Naturalness, latency | Audit, control, language coverage |
| Early LLM start on partial transcripts | Lower latency | Wasted compute when the caller continues |
| Filler phrases while tools run | Perceived responsiveness | Can feel scripted; must never imply facts |
| Larger LLM | Better reasoning | TTFT and cost; route only complex turns to it |
| Self-hosted Indic ASR/TTS | Language quality, residency | GPU operations burden |

## 12. Industry implementation

Production voice agents in 2025–26 converged on streaming cascaded pipelines with improved end-of-turn detection, plus growing use of speech-to-speech models where audit requirements allow. Open real-time frameworks provide session management, VAD and turn-taking components; telephony providers expose SIP and WebRTC media streams to AI pipelines. In India, Indic ASR and TTS models from public research programmes and domestic AI companies have made code-switched, multi-language voice agents practical — and evaluation on real telephony audio remains the step teams most often underinvest in.

## 📅 Current examples (as of Dec 2026)

- **Real-time frameworks:** LiveKit Agents, Pipecat, cloud real-time/speech-to-speech APIs from major model providers.
- **Indic speech:** AI4Bharat models (e.g., IndicConformer-family ASR, Indic TTS), Sarvam AI speech models, cloud Indic ASR/TTS services.
- **VAD / turn detection:** Silero VAD and semantic turn-detection models bundled with real-time frameworks.
- **Telephony:** SIP trunking via telecom carriers and CPaaS providers; WebRTC for app-based calls.

## 13. Hands-on lab

1. Build a cascaded voice agent with an open real-time framework: streaming ASR, an LLM with one tool, streaming TTS.
2. Instrument per-stage timestamps; produce a latency waterfall per turn and first-audio p95 over 100 simulated calls.
3. Compare fixed-silence vs semantic end-of-turn detection on recordings with natural pauses; measure cut-off rate.
4. Implement barge-in and verify playback stops within 200 ms; check the agent's context records the interruption.
5. Evaluate ASR WER separately on English, Hindi and code-switched telephony-quality audio.

## 14. Architect's take: the banking read

Voice is where a bank's agent platform meets its highest-volume customer channel, so every platform capability is stressed at once: inference latency (Ch 32), streaming backends (Ch 6), identity and autonomy (Ch 19–20), observability (Ch 16) and evaluation (Ch 33). Design voice on the same platform as text agents — same gateway, policies, tools and traces — with voice-specific layers (media, ASR, TTS, turn-taking) plugged in. Treat transcripts and recordings as regulated records, and make human handoff with context a non-negotiable requirement.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. What is first-audio latency at p95, and how often do callers get cut off or talk over the agent?
2. How does accuracy compare across Hindi, English and code-switched calls?
3. What share of calls are resolved correctly without transfer — and what's the repeat-call rate?
4. When the agent hands off, does the human see the full context?

**Decision cue:** judge voice pilots on correct resolution and repeat-call rate, not containment alone — containment without correctness just moves the cost to the next call.

## Governance & security lens

Voice adds recordings and biometric-adjacent data (voiceprints if used for authentication), real-time disclosure risk, and impersonation risk from synthetic voices. Controls: recording consent and retention per policy; masking of sensitive numbers in transcripts; identity verification before account data; no PIN/OTP capture by voice outside approved flows; real-time guardrails on outgoing speech; deepfake-aware authentication; transcripts as part of the decision record (Ch 16). Governing question: **for any call, can we reproduce what the customer said, what the agent heard, what it decided, and what it said back?**

## Interview-ready lines

- "Voice is a latency budget with a model inside it."
- "End-of-turn detection usually saves more time than a faster model."
- "Keep text in the middle where audits, guardrails and tools live."
- "Judge voice agents on correct resolution and repeat calls, not containment."
- "Normalize and read back every amount, date and identifier."

## Interview Questions & Answers

**Q1 [Senior]: What are the stages of a cascaded voice agent and where does latency come from?**

Telephony or WebRTC carries audio in; VAD and end-of-turn detection decide when the caller has finished; streaming ASR turns audio into text; the agent — LLM plus tools — decides the response; streaming TTS speaks it; audio goes back out. Latency accumulates from network hops, the end-of-turn wait, ASR finalization, LLM time to first token plus any tool calls, and TTS time to first audio. End-of-turn detection and LLM prefill are usually the largest controllable parts.

**Q2 [Architect]: Design a voice platform for 1,500 concurrent banking calls with sub-second responsiveness and Hindi-English code-switching.**

SIP trunks into a media gateway; a session actor per call streaming audio to a code-switch-capable streaming ASR, driving the agent inside our standard harness, and streaming TTS back. Separate GPU pools for ASR, LLM and TTS, co-located in one region, sized from speaking-time and turn-rate assumptions and validated by load tests. A per-stage p95 latency budget targeting first audio under about a second, semantic end-of-turn detection, barge-in that stops playback within 200 ms, prefix-cached short prompts and routing of most turns to a smaller model. Identity verification before account data, real-time guardrails on outgoing text, deterministic normalization of amounts and dates with read-back, human handoff with context, and full tracing with transcripts as records.

**Q3 [Senior]: How do you implement barge-in correctly?**

With full-duplex audio and echo cancellation so the system can listen while speaking. When VAD detects caller speech that isn't a backchannel, playback stops within roughly 100–200 ms, any queued TTS is discarded, and the agent's context is updated to show its last utterance was interrupted and how much was actually played. Otherwise the agent assumes the caller heard everything and the conversation drifts. Then the new caller turn is processed normally.

**Q4 [Architect]: Cascaded pipeline or speech-to-speech model for a bank?**

For regulated flows I'd default to cascaded or hybrid. Text in the middle gives transcripts as records, lets guardrails and policy checks run before anything is spoken, and keeps the full agent harness and tools in play; it also lets me pick the best ASR and TTS for each Indian language. Speech-to-speech can be more natural and faster, so I'd consider it for low-risk conversational segments, provided we can log, audit and constrain what it says.

**Q5 [Principal]: Transfer rates rose after a latency optimization. How do you investigate?**

I'd look at turn-level data rather than averages: cut-off rate (false end-of-turn), talk-over and barge-in events, response gaps, and repeat questions — segmented by language, age band, channel and call reason. A common cause is end-of-turn tuning: shorter silence timeouts cut off people who pause mid-sentence. I'd compare transcripts from transferred calls before and after the change, then fix with semantic end-of-turn detection and per-segment tuning, measuring correct resolution, not just latency.

**Q6 [Senior]: How do you evaluate ASR for an Indian contact centre?**

On real telephony-quality audio, not clean recordings, with word and character error rates reported separately for English, Hindi, other languages and code-switched speech. I'd add entity accuracy for amounts, dates, account and card identifiers, because those errors matter most and average WER hides them. And I'd measure the downstream effect — argument accuracy and task success — since some ASR errors are harmless while others change the outcome.

**Q7 [Architect]: What real-time guardrails does a banking voice agent need?**

Checks on the text before it's spoken: no account disclosure before identity verification, no unauthorized commitments or mis-selling language, no reading back full sensitive numbers. Detection of distress, vulnerability or abuse with routing to a human. No collection of PINs or OTPs by voice outside approved flows. Masking in transcripts and logs, recording consent and retention rules. The checks must be fast enough — small classifiers on sentence fragments — that they don't break streaming.

**Q8 [Principal]: How would you reduce first-audio latency from 1.6 seconds to under 1 second?**

Measure per stage at p95 first. Then the usual wins: replace fixed silence timeouts with semantic end-of-turn detection; start LLM prefill on the stable partial transcript; shorten and cache the prompt; route simple turns to a smaller, faster model; stream TTS from the first clause; pre-fetch likely data when the call connects; run tool calls in parallel and speak a factual acknowledgement while they run; and co-locate ASR, LLM and TTS to remove cross-region hops. I'd verify each change against cut-off rate and task success so latency gains don't cost correctness.
