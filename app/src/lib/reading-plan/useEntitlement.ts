/**
 * useEntitlement — one /me check for the S442 plan pages (partner + teacher).
 *
 * S178 pattern: hydrate the native Bearer token before /me, or an entitled
 * partner on native is checked anonymously and locked out.
 */

import { useEffect, useState } from "react";
import { getSubscriptionMe } from "../api";
import { loadStoredNativeToken } from "../native-auth";
import { hasJwtCookie } from "../display-prefs-sync";
import { isPlanEntitled, isTeacherEntitled } from "./plan-lock";
import { clearMeSnapshot, isUnreachableError, readOfflineMe, saveMeSnapshot } from "../offlineEntitlement";

export interface Entitlement {
  loading: boolean;
  signedIn: boolean;
  partner: boolean;
  teacher: boolean;
}

export function useEntitlement(): Entitlement {
  const [ent, setEnt] = useState<Entitlement>({
    loading: true,
    signedIn: false,
    partner: false,
    teacher: false,
  });
  useEffect(() => {
    let cancelled = false;
    void loadStoredNativeToken().then(() => {
      if (cancelled) return;
      const signedIn = hasJwtCookie();
      getSubscriptionMe()
        .then((me) => {
          if (cancelled) return;
          saveMeSnapshot(me);
          setEnt({
            loading: false,
            signedIn,
            partner: isPlanEntitled(me.status),
            teacher: isTeacherEntitled(me.status, me.tier),
          });
        })
        .catch((err) => {
          if (cancelled) return;
          // S578 — no signal: stand on the last confirmed membership while it
          // is inside the offline grace (lib/offlineEntitlement.ts), the same
          // as the reader does, so a partner's plan and notes open offline.
          // The server answering "no session" is not offline: forget it.
          let me = null;
          if (isUnreachableError(err)) me = readOfflineMe();
          else clearMeSnapshot();
          setEnt({
            loading: false,
            signedIn,
            partner: me ? isPlanEntitled(me.status) : false,
            teacher: me ? isTeacherEntitled(me.status, me.tier) : false,
          });
        });
    });
    return () => {
      cancelled = true;
    };
  }, []);
  return ent;
}
