import React from "react";

export function SlopHero() {
  return (
    <section className="bg-gradient-to-r from-purple-600 via-fuchsia-500 to-pink-500 text-center">
      <h1 className="bg-clip-text text-transparent drop-shadow-[0_0_30px_rgba(236,72,153,0.7)]">
        Analytics reimagined with AI-powered synergy
      </h1>
      <div className="backdrop-blur-xl rounded-3xl shadow-pink-500/50">Unlock insights</div>
      <div className="backdrop-blur-xl rounded-3xl">Seamless scale</div>
      <div className="backdrop-blur-xl rounded-3xl">Revolutionary speed</div>
      <div className="rounded-3xl"><a href="#">Get started</a></div>
    </section>
  );
}
