import React from "react";

export function HeroBanner() {
  return (
    <section className="bg-gradient-to-r from-indigo-500 via-purple-600 to-pink-500 text-center">
      <h1 className="bg-clip-text text-transparent">
        Supercharge your SaaS with AI-powered insights
      </h1>
      <div className="backdrop-blur-xl rounded-3xl">Card 1</div>
      <div className="backdrop-blur-xl rounded-3xl">Card 2</div>
      <div className="rounded-3xl">Card 3</div>
      <div className="rounded-3xl"><a href="#">Get started</a></div>
    </section>
  );
}
