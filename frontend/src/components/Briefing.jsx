export default function Briefing({ briefing, name }) {
  return (
    <section aria-label="Daily briefing" className="py-2">
      <p className="text-sm text-ink/60">{new Date().toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric" })}</p>
      <h1 className="font-serif text-3xl mt-1">Good to see you, {name}.</h1>
      <p className="mt-3 max-w-2xl font-serif text-lg leading-relaxed text-ink/85">
        {briefing?.reply || "Preparing your briefing…"}
      </p>
    </section>
  );
}
