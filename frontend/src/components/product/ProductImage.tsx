"use client";
import { useState } from "react";
import { cx } from "@/lib/format";

/** <img> with a graceful fallback so a dead image URL never leaves a hole in the layout. */
export function ProductImage({ src, alt, className }: { src: string | null; alt: string; className?: string }) {
  const [failed, setFailed] = useState(false);
  if (!src || failed) {
    return (
      <div className={cx("flex items-center justify-center bg-leaf-soft font-display text-3xl font-bold text-leaf", className)} aria-label={alt} role="img">
        {alt.trim().charAt(0).toUpperCase()}
      </div>
    );
  }
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={src} alt={alt} loading="lazy" onError={() => setFailed(true)} className={cx("object-cover", className)} />;
}
