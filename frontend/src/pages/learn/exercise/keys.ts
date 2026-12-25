/** The keys of a card that asks something: an exercise, or a word to remember. Its form is marked `data-exercise`. */
import { useEffect, type RefObject } from "react";

/** A digit picks the choice with that number, Ctrl + Enter checks from anywhere, and Enter goes on when nothing smaller than the card
    has the focus. */
export function useKeys(form: RefObject<HTMLFormElement | null>) {
  useEffect(() => {
    const press = (e: KeyboardEvent) => {
      const root = form.current, at = e.target as HTMLElement;
      const nowhere = at.contains(root), inside = !!root?.contains(at);
      // With several exercises on a page a key belongs to the one that has the focus.
      if (!root || e.defaultPrevented || e.isComposing || e.altKey || !(inside || (nowhere && document.querySelectorAll("[data-exercise]").length === 1))) return;
      const control = e.ctrlKey || e.metaKey;
      if (e.key === "Enter" && (control || nowhere)) {
        const on = root.querySelector<HTMLElement>("[data-main]");
        if (on) on.click();
        else root.requestSubmit();
      } else if (/^[1-9]$/.test(e.key) && !control && !(at instanceof HTMLTextAreaElement)) root.querySelectorAll<HTMLElement>("[data-pick]")[Number(e.key) - 1]?.click();
      else return;
      e.preventDefault();
    };
    document.addEventListener("keydown", press);
    return () => document.removeEventListener("keydown", press);
  }, [form]);
}
