/** Keeps a fault in one page from taking the whole program down: the frame stays, and the page can be opened again. */
import { Component, type ReactNode } from "react";
import { State } from "./States";
import { Button } from "./Button";
import { useSay } from "@/text/language";

export class Guarded extends Component<{ place: string; children: ReactNode }, { failed: boolean }> {
  override state = { failed: false };
  static getDerivedStateFromError = () => ({ failed: true });
  override componentDidUpdate(before: { place: string }) {
    if (this.state.failed && before.place !== this.props.place) this.setState({ failed: false });
  }
  override render() {
    return this.state.failed ? <Broken again={() => this.setState({ failed: false })} /> : this.props.children;
  }
}
function Broken({ again }: { again: () => void }) {
  const say = useSay();
  return (
    <main id="main" tabIndex={-1} style={{ padding: "1.5rem" }}>
      <State icon="warn" tone="check" title={{ hi: "यह पेज नहीं खुल पाया", en: "This page could not be shown" }} text={{ hi: "जो आपने लिखा और जो सहेजा गया, वह सुरक्षित है।", en: "What you wrote and saved is safe." }}>
        <Button kind="main" icon="review" onClick={again}>{say({ hi: "फिर खोलें", en: "Open again" })}</Button>
        <Button kind="quiet" onClick={() => location.reload()}>{say({ hi: "पूरा प्रोग्राम फिर खोलें", en: "Reload the program" })}</Button>
      </State>
    </main>
  );
}
