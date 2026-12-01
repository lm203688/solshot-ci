"""CI-only patcher for Solshot: injects a slow hands-free tour for App Store screenshots.

Runs inside the GitHub Actions workspace only; the repo source is untouched.
"""

import pathlib
import sys

TOUR = """
  // CI screenshot tour: sweeps the page slowly, then opens the location and settings sheets.
  useEffect(() => {
    let alive = true;
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    const scroll = (y) => {
      if (scrollRef.current) scrollRef.current.scrollTo({ y, animated: false });
    };
    (async () => {
      await wait(2500);
      if (!alive) return;
      update({ units: 'imperial', use24: true, dms: false });
      await wait(1500);
      for (let i = 0; i <= 11; i += 1) {
        if (!alive) return;
        scroll(i * 150);
        await wait(6500);
      }
      if (!alive) return;
      scroll(0);
      await wait(3000);
      if (!alive) return;
      setLocationOpen(true);
      await wait(14000);
      if (!alive) return;
      setLocationOpen(false);
      await wait(2500);
      setSettingsOpen(true);
      await wait(20000);
    })();
    return () => {
      alive = false;
    };
  }, [update]);
"""


def patch():
    app = pathlib.Path("App.js")
    s = app.read_text()

    if "useRef" not in s.split("\n")[0]:
        s = s.replace(
            "import React, { useCallback, useEffect, useMemo, useState } from 'react';",
            "import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';",
            1,
        )

    if "scrollRef" not in s:
        anchor = "  const [aiBusy, setAiBusy] = useState(false);"
        if anchor not in s:
            sys.exit("anchor missing: aiBusy state")
        s = s.replace(anchor, anchor + "\n  const scrollRef = useRef(null);", 1)
        if "<ScrollView ref={scrollRef}" not in s:
            s = s.replace("<ScrollView\n", "<ScrollView\n        ref={scrollRef}\n", 1)
            if "<ScrollView ref={scrollRef}" not in s:
                s = s.replace("<ScrollView ", "<ScrollView ref={scrollRef} ", 1)

    if "CI screenshot tour" in s:
        print("App.js already patched")
    else:
        anchor = "  const locationCard = ("
        if anchor not in s:
            sys.exit("anchor missing: locationCard")
        s = s.replace(anchor, TOUR + "\n" + anchor, 1)
        print("App.js patched")

    app.write_text(s)


if __name__ == "__main__":
    patch()
