*00  /  Source audit  /  20 December 2026*    ·    [[Lab Notebook]]

# What survived in the archive?

The original [checkout](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) identifies [romantrnt/object-tracking at 5e98fcf](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181). It was clean on inspection. The source title and author are in [CITATION.cff](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/CITATION.cff). The repository contains no field rows in [observations.csv](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/observations.csv). The [installation summary](lab/history/README.md) and [verification log](lab/history/verify/reproduction.log) describe a prior local installation.

```sh
cd vault/lab/.runtime/original
git --no-optional-locks status --short --branch
git rev-parse HEAD
git rev-parse --is-shallow-repository
git show -s --format='%H %cI %s'
```

**Git evidence.** The checkout reported `true` for shallow history. Its visible commit was recorded on 20 December 2026 at 03:42:06 +03:00 with the subject “Trace motion from MEMS to the wall with asynchronous error-state fusion and display prediction”. A title describes a change. It does not document the author's entire sequence of trials.

**Original editions.** [English](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/README.md) · [Русский](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/README.ru.md) · [简体中文](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/README.zh-CN.md) · [English PDF](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/dist/Object-Tracking-EN.pdf) · [Русский PDF](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/dist/Object-Tracking-RU.pdf) · [中文 PDF](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/dist/Object-Tracking-ZH.pdf).

**New work.** Keep the checkout and previous build intact. Store generated records on the second drive. An installation check showed 39 GiB free there. Use a temporary Git archive for any command that regenerates files. See [[01 Rebuild]].

**Unknown.** Author intent beyond the documented text, discarded prototypes and real device accuracy have no direct evidence here. The new entries record a reconstruction.

[[Upstream chronology|Trace the nine changes recovered from GitHub]]

See [[Sources]] for the papers, dataset editions and component documentation used in the new work.

**Later work.** The [[Public edition]] descends from this commit in a separate worktree. Earlier claims here refer to the 56-page revision. [[67 The public edition]] records the versions and dates.

## Sealed reconstruction

[[73 What survived the clean build]] records the exact manifest and chain of comparisons. The [manifest of the source snapshot](lab/provenance/OT-002.json) is immutable. Later experiments live alongside that numbered archive.
