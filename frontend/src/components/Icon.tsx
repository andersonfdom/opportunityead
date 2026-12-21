import parse from "html-react-parser";
import paths from "../data/icons.json";
export function Icon({ name }: { name: string }) {
  return (
    <svg
      className={"icon icon--" + name}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {parse(paths[name as keyof typeof paths] || paths.book)}
    </svg>
  );
}
