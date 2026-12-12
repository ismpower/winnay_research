# Pre-registration P3, addendum 1: registration commit and researcher declaration

**Date:** 2026-12-12. This addendum changes nothing in the hypothesis, criteria
or falsifiers of `docs/PREREGISTRATION_P3.md`. It identifies the registration
commit and records the researcher's declaration of previously seen data
(section 7, step 1). It is committed **before** any search for P3 data is run.

## 1. Registration commit

- **Commit:** "Register P3: free metal nanoparticles". It is the **parent of the
  commit that adds this file**; `git log -2 -- docs/PREREGISTRATION_P3_ADDENDUM_1.md`
  and its parent give its hash. Its own parent is `3c3dd16` ("Draft
  pre-registration P3: free metal nanoparticles (not registered)").
- **What the registration commit changed:** only `docs/PREREGISTRATION_P3.md`
  (status line, R1-P3 to R5-P3 marked confirmed, section 6 hash table). The
  code, tests, table script and table are byte-identical to the draft commit
  `3c3dd16`.
- **State of GitHub at the time of writing (checked 2026-12-12, 19:59 UTC):**
  `main` was at `3c3dd16` (the draft), and the tag `p3-registered` pointed to
  `3c3dd16`. The registration commit was not yet on GitHub. The registration
  is public once the registration commit and this addendum are on `main`.
- The commit hash is the authoritative identifier, as for P2. Any later move of
  the `p3-registered` tag is recorded in the next addendum.
- **Frozen inputs re-checked 2026-12-12:** all ten files listed in section 6 of
  the registration match their registered SHA-256 hashes.

## 2. Researcher declaration (previously seen data)

Collected 2026-12-12 at 19:59 UTC, by direct question.

1. **Nanoparticle heat-capacity data seen outside the repository:** none. In
   the researcher's words: "none. i am discovering the field as i go".
2. **Repository contents:** no nanoparticle heat-capacity data are held in this
   repository. `reference/` and `data/` hold aluminium, niobium, lead and
   superconductor-listing material only.
3. **Old E3 corpus:** the 2026-08-02 audit records (`audits/2026-08-02_initial/`)
   were searched by file name and text for nanoparticle, cluster, powder and
   Cu/Ag/Au/Pd/Pt heat-capacity material. Nothing was found apart from one
   bulk heat-capacity constant in a materials-database extraction guide, which
   is not nanoparticle data.
4. **Assistant:** the training prior declared in the registration's blindness
   statement stands. No nanoparticle heat-capacity data have been opened.

## 3. Exclusion rules adopted for screening

- **E-a.** When the qualifying list is presented, the researcher is shown only
  the reference (authors, journal, year, title) of each candidate, never its
  data, and declares for each whether it is recognised. Recognised candidates
  are excluded, and the decision is recorded in the screening addendum before
  any data are opened.
- **E-b.** The assistant's training prior does not count as having seen a
  specific dataset, but any specific result the assistant sees during
  screening (in an abstract, a figure thumbnail or a search snippet) is
  entered in the exposure log, and that dataset is excluded.
- **E-c.** Aluminium, and any insulating crystal, stay out of scope: P1 and P2
  remain blind.

## 4. Next

Blind, methods-only screening (section 7, step 2), run only after this addendum
and the registration commit are on `main`. Its result, the qualifying list and
the exposure log go in `docs/PREREGISTRATION_P3_ADDENDUM_2.md`.
