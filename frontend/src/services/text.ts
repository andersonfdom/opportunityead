import { decodeHTML } from "entities";

export function plainText(html: string) {
  return decodeHTML(html.replace(/<[^>]+>/g, " "))
    .replace(/\s+/g, " ")
    .trim();
}
