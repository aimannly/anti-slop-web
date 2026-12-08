import React from "react";

interface HeroProps {
  clinicCount: number;
}

export function SlopHero({ clinicCount }: HeroProps) {
  return (
    <section className="bg-gradient-to-r from-purple-600 to-pink-500 py-24">
      <h1 className="bg-clip-text text-transparent">
        Supercharge your workflow with seamless automation
      </h1>
      <img src="https://placehold.co/800x400" alt="demo" />
      <a href="#">Get started</a>
    </section>
  );
}
