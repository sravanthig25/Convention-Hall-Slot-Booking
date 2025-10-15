import Calendar from "react-calendar";
import "react-calendar/dist/Calendar.css";

export default function CalendarView({ onDateSelect }) {
  return (
    <div className="p-4 bg-white shadow rounded">
      <h2 className="text-xl font-bold mb-2">Check Availability</h2>
      <Calendar
        onChange={onDateSelect}
        className="border rounded"
      />
    </div>
  );
}
