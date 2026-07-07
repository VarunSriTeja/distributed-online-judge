import { useEffect, useState } from "react";
import client from "../api/client";
import type { Problem } from "../types";

// Best-effort id -> Problem lookup, built from the public problem list.
// Callers should fall back to showing the raw problem id if a lookup misses.
export function useProblemLookup() {
  const [lookup, setLookup] = useState<Record<number, Problem>>({});

  useEffect(() => {
    client
      .get<Problem[]>("/problems")
      .then((res) => {
        const map: Record<number, Problem> = {};
        res.data.forEach((p) => {
          map[p.id] = p;
        });
        setLookup(map);
      })
      .catch(() => {
        // best-effort only
      });
  }, []);

  return lookup;
}
