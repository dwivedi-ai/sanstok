/** Ways out of the desk: the text in either script or both, as a file, on paper. */
import { hasDevanagari, iast } from "@/text/iast";

export const inBoth = (text: string): string => text.split("\n").map(line => (hasDevanagari(line) ? `${line}\n${iast(line)}` : line)).join("\n");

export function saveFile(name: string, text: string): void {
  const link = document.createElement("a"), url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
  link.href = url;
  // What Windows and Android refuse in the name of a file.
  link.download = `${name.replace(/[\\/:*?"<>|\u0000-\u001f]+/g, " ").trim().slice(0, 80) || "sanstok"}.txt`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}
