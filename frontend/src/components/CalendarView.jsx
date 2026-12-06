import { api } from "../services/api";

export default function CalendarView({ events, onChange }) {
  const grouped = events.reduce((acc, e) => {
    const day = new Date(e.start).toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" });
    (acc[day] = acc[day] || []).push(e);
    return acc;
  }, {});
  return (
    <section aria-label="Calendar" className="rounded-lg border border-line bg-white">
      <h2 className="border-b border-line px-4 py-3 font-serif text-lg">Calendar</h2>
      <div className="divide-y divide-line">
        {Object.entries(grouped).map(([day, list]) => (
          <div key={day} className="px-4 py-3">
            <h3 className="text-sm font-medium">{day}</h3>
            <ul className="mt-1 space-y-1">
              {list.map((e) => (
                <li key={e.id} className="flex items-center justify-between text-sm">
                  <span><span className="text-ink/55">{new Date(e.start).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span> {e.title}</span>
                  <button onClick={async () => { await api.deleteEvent(e.id); onChange(); }} className="text-xs text-ink/50 underline">Cancel</button>
                </li>
              ))}
            </ul>
          </div>
        ))}
        {!events.length && <p className="px-4 py-6 text-sm text-ink/60">Nothing scheduled. Try “schedule dentist tomorrow at 3pm”.</p>}
      </div>
    </section>
  );
}
