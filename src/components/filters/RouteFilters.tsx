import { motion, useReducedMotion } from "framer-motion";
import { ArrowDown } from "lucide-react";

import { Button } from "@/components/ui/button";
import type { RouteFilter, RouteId, TrailRoute } from "@/types/trail";

interface RouteFiltersProps {
  routeOrder: RouteId[];
  routes: Record<RouteId, TrailRoute>;
  visibleFilter: RouteFilter;
  onFilterChange: (filter: RouteFilter) => void;
}

export function RouteFilters({
  routeOrder,
  routes,
  visibleFilter,
  onFilterChange,
}: RouteFiltersProps) {
  const reduceMotion = useReducedMotion();
  const items: Array<{ id: RouteFilter; label: string; color?: string }> = [
    { id: "all", label: "All Routes" },
    ...routeOrder.map((routeId) => ({
      id: routeId,
      label: routes[routeId].tribe,
      color: routes[routeId].color,
    })),
  ];

  return (
    <div
      role="group"
      aria-label="Filter routes by nation"
      className="grid grid-cols-2 gap-3 sm:flex sm:flex-wrap"
    >
      {items.map((item) => {
        const isActive = visibleFilter === item.id;

        return (
          <Button
            key={item.id}
            type="button"
            variant="ghost"
            aria-pressed={isActive}
            onClick={() => onFilterChange(item.id)}
            className={`relative h-11 w-full justify-center overflow-hidden border px-2 focus-visible:ring-stone-800 sm:w-auto sm:px-4 ${
              isActive
                ? "border-stone-700! text-stone-950 shadow-[0_10px_24px_rgba(55,39,18,0.06)]"
                : "border-stone-400/18 bg-white/55 text-stone-700 hover:bg-white/72 hover:text-stone-950"
            }`}
          >
            {isActive ? (
              <motion.span
                layoutId={reduceMotion ? undefined : "route-filter-pill"}
                className="absolute inset-0 rounded-full bg-[linear-gradient(180deg,rgba(245,239,223,0.98),rgba(239,230,209,0.92))]"
                transition={{ type: "spring", bounce: 0.2, duration: 0.45 }}
              />
            ) : null}

            {item.color ? (
              <span
                className="relative z-10 mr-2 h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: item.color }}
              />
            ) : null}
            <span className="relative z-10">{item.label}</span>
          </Button>
        );
      })}
      {visibleFilter !== "all" ? (
        <a
          href="#route-details"
          className="col-span-2 inline-flex min-h-11 items-center justify-center gap-2 rounded-full px-3 text-sm font-semibold underline underline-offset-4 hover:bg-white/60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-stone-800"
        >
          View route details
          <ArrowDown aria-hidden="true" className="h-4 w-4" />
        </a>
      ) : null}
    </div>
  );
}
