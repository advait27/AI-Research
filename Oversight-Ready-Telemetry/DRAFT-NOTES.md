# Draft notes for Adi (Paper 5, oversight-ready telemetry)

Drafted 10 Dec 2026. Seven pages in the HICSS format of Papers 2-4.

## Before submission
1. **Read the paper against Paper 2.** This is a direct sequel and reuses the
   AdequacyBench corpus. It cites Paper 2 in the third person
   ("Dharmadhikari, 2026"). The anonymized version drops the GitHub URL from
   that reference. Check the minitrack's rules on citing your own work under review.
2. **Pick the venue with the 5-paper cap in mind.** Papers 2, 3 and 4 already
   target HICSS-61; this would be the fourth. Submitting two AdequacyBench papers
   to the same conference risks reviewers seeing them as one contribution split
   in two. Options: a different HICSS-61 minitrack from Paper 2, or the
   venues the topic doc suggested (FAccT, AIES, an OpenTelemetry/observability
   venue).
3. **Paper 2's reference list needs two fixes.** The current arXiv versions of
   Nian et al. (2604.05485, v4) and Wang et al. (2606.04990, v6) list authors in
   a different order, with different names, from Paper 2's references. This paper uses
   the current versions.
4. **Decide whether to make it public.** Nothing has been pushed to GitHub.

## What was verified (10 Dec 2026)
- arXiv metadata (title, authors, year) for 2607.00941, 2607.14309,
  2606.20634, 2605.12078, 2604.04604, 2604.05485, 2505.23643, 2503.18813,
  2504.11703, 2606.04990.
- Crosby & Wallach 2009 (USENIX Security, pp. 317-334) on ACM DL; Schneier &
  Kelsey 1999 (TISSEC 2(2) 159-176, DOI) on ACM DL; Dapper tech report and
  its "one in 1,024" sampling figure on the Google PDF.
- OpenTelemetry GenAI conventions: cloned the repository on 10 Dec 2026.
  103 attribute keys across the registries, all marked development, none for
  verdicts, approvals, capabilities, labels or derivation. v0.1.0 is the first
  standalone release.
- CoSAI issue #739 (opened 20 Nov 2026 by Jeff Leva): its asks, and its
  statement that authorisation fields belong in OCSF, were checked on the
  issue page.
- Shapley (1953) and Regulation (EU) 2024/1689 are standard references and
  were not re-fetched.

## Limits stated in the paper
- Generated corpus; JSON bytes, not OTLP; the runtime that writes sink
  assertions is correct by construction, so the value of checkability is
  argued, not measured. A fault-injection experiment would be a good addition
  if a reviewer asks.
