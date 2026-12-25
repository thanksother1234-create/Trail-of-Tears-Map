import { ArrowLeft, ChevronDown } from "lucide-react";

const focusRing = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-300";

export function PortfolioNavigation() {
  return (
    <nav
      aria-label="Riley Griffin portfolio"
      className="mb-4 flex flex-wrap items-start justify-between gap-x-5 border-b border-white/12 pb-2 text-sm text-stone-200"
    >
      <a
        href="https://rileygr.dev/"
        className={`inline-flex min-h-11 items-center gap-2 rounded-sm hover:text-white ${focusRing}`}
      >
        <ArrowLeft size={15} aria-hidden="true" />
        Back to portfolio
      </a>

      <details
        className="group min-w-0"
        onKeyDown={(event) => {
          const disclosure = event.currentTarget;
          if (event.key !== "Escape" || !disclosure.open) return;
          event.preventDefault();
          disclosure.open = false;
          disclosure.querySelector("summary")?.focus();
        }}
      >
        <summary
          className={`flex min-h-11 cursor-pointer list-none items-center gap-2 rounded-sm hover:text-white [&::-webkit-details-marker]:hidden ${focusRing}`}
        >
          Explore projects
          <ChevronDown size={15} aria-hidden="true" className="group-open:rotate-180" />
        </summary>
        <ul className="space-y-1 border-l border-white/15 pl-3">
          <li>
            <a
              href="https://relay.rileygr.dev/"
              className={`inline-flex min-h-11 items-center rounded-sm hover:text-white ${focusRing}`}
            >
              Relay Engineering
            </a>
          </li>
          <li aria-current="page" className="flex min-h-11 flex-wrap items-center gap-x-2 text-stone-100">
            Trail of Tears Atlas
            <span className="text-xs text-stone-300">Current project</span>
          </li>
        </ul>
      </details>
    </nav>
  );
}
