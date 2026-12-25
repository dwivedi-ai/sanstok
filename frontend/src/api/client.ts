/** The link to the program on this computer. Shapes come from `schema.d.ts` (npm run types). */
import type { Bi } from "./shapes";
import type { paths } from "./schema";

const BASE = "/api/v1";
type Method = "get" | "post" | "put" | "patch" | "delete";
type Short<P> = P extends `/api/v1${infer Rest}` ? Rest : never;
type Full<P extends string> = `/api/v1${P}` & keyof paths;
/** The addresses that answer to a method, written without "/api/v1". */
export type Address<M extends Method> = { [P in keyof paths]: paths[P] extends Record<M, { responses: unknown }> ? Short<P> : never }[keyof paths];
type Route<P extends string, M extends Method> = paths[Full<P>] extends Record<M, infer R> ? R : never;
type Json<T> = T extends { content: { "application/json": infer J } } ? J : never;
type Good<R> = R extends { responses: infer A } ? Json<A extends { 200: infer X } ? X : A extends { 201: infer X } ? X : never> : never;
export type Answer<P extends string, M extends Method = "get"> = Good<Route<P, M>>;
type Body<R> = R extends { requestBody: infer B } ? { body: Json<B> } : R extends { requestBody?: infer B } ? { body?: Json<NonNullable<B>> } : { body?: never };
type Params<R> = R extends { parameters: { path: infer X } } ? { path: X } : { path?: never };
type Query<R> = R extends { parameters: { query: infer X } } ? { query: X } : R extends { parameters: { query?: infer X } } ? { query?: X } : { query?: never };
/** `keepalive`: the browser finishes the request even when the page is closed; only for what is smaller than 64 kB. */
type Input<R> = Body<R> & Params<R> & Query<R> & { signal?: AbortSignal; keepalive?: boolean };
/** The details may be left out where none is required. */
type Rest<R> = Record<never, never> extends Input<R> ? [input?: Input<R>] : [input: Input<R>];

/** What went wrong, with a message for the person. `code` is "offline" when the program does not answer. */
export class Problem extends Error {
  constructor(readonly code: string, readonly say: Bi, readonly status = 0, readonly fields: string[] = [], readonly retryAfter?: number) {
    super(say.en);
    this.name = "Problem";
  }
}
export const isAborted = (e: unknown): boolean => e instanceof DOMException && e.name === "AbortError";
export const asProblem = (e: unknown): Problem =>
  e instanceof Problem ? e : new Problem("page.fault", { hi: "यहाँ कुछ गड़बड़ हुई। पेज फिर खोलें।", en: "Something went wrong here. Open the page again." });
const OFFLINE: Bi = { hi: "प्रोग्राम जवाब नहीं दे रहा।", en: "The program is not answering." };

/** Told of every answer and every silence, so the page can show that the program is not running. */
export const link = { heard: (_there: boolean) => {} };

export function address(path: string, values: Record<string, unknown> = {}, query: Record<string, unknown> = {}): string {
  const filled = path.replace(/\{(\w+)\}/g, (_, name: string) => encodeURIComponent(String(values[name])));
  const asked = new URLSearchParams();
  for (const [name, value] of Object.entries(query)) for (const one of Array.isArray(value) ? value : [value]) if (one !== undefined && one !== null && one !== "") asked.append(name, String(one));
  return BASE + filled + (asked.size ? `?${asked}` : "");
}

async function ask(method: Method, path: string, input: { path?: unknown; query?: unknown; body?: unknown; signal?: AbortSignal; keepalive?: boolean } = {}): Promise<unknown> {
  let reply: Response;
  try {
    reply = await fetch(address(path, input.path as Record<string, unknown>, input.query as Record<string, unknown>), {
      method: method.toUpperCase(),
      signal: input.signal,
      keepalive: input.keepalive,
      ...(input.body === undefined ? {} : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(input.body) }),
    });
  } catch (e) {
    if (isAborted(e)) throw e;
    link.heard(false);
    throw new Problem("offline", OFFLINE);
  }
  const answer: unknown = await reply.json().catch(() => null);
  const error = (answer as { error?: { code: string; message: Bi; fields?: string[] } } | null)?.error;
  // The development server answers 5xx without our shape when the program is not running.
  link.heard(reply.ok || !!error);
  if (reply.ok) return answer;
  if (!error) throw new Problem("offline", OFFLINE, reply.status);
  throw new Problem(error.code, error.message, reply.status, error.fields ?? [], Number(reply.headers.get("Retry-After")) || undefined);
}

export const api = {
  get: <P extends Address<"get">>(path: P, ...[input]: Rest<Route<P, "get">>) => ask("get", path, input) as Promise<Answer<P, "get">>,
  post: <P extends Address<"post">>(path: P, ...[input]: Rest<Route<P, "post">>) => ask("post", path, input) as Promise<Answer<P, "post">>,
  put: <P extends Address<"put">>(path: P, ...[input]: Rest<Route<P, "put">>) => ask("put", path, input) as Promise<Answer<P, "put">>,
  patch: <P extends Address<"patch">>(path: P, ...[input]: Rest<Route<P, "patch">>) => ask("patch", path, input) as Promise<Answer<P, "patch">>,
  delete: <P extends Address<"delete">>(path: P, ...[input]: Rest<Route<P, "delete">>) => ask("delete", path, input) as Promise<Answer<P, "delete">>,
};
