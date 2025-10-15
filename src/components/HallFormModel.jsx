import { useState } from "react";

export default function HallFormModal({ onClose, onSave }) {
  const [form, setForm] = useState({
    name: "",
    location: "",
    capacity: "",
    price: "",
  });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(form);
  };

  return (
    <div className="fixed inset-0 flex items-center justify-center bg-black bg-opacity-40">
      <div className="bg-white p-6 rounded-xl w-96 space-y-4">
        <h2 className="text-2xl font-bold">Add / Edit Hall</h2>
        <form onSubmit={handleSubmit} className="space-y-3">
          <input name="name" placeholder="Hall Name" onChange={handleChange} className="w-full p-2 border rounded"/>
          <input name="location" placeholder="Location" onChange={handleChange} className="w-full p-2 border rounded"/>
          <input name="capacity" placeholder="Capacity" onChange={handleChange} className="w-full p-2 border rounded"/>
          <input name="price" placeholder="Price/hr" onChange={handleChange} className="w-full p-2 border rounded"/>
          <div className="flex justify-end space-x-2">
            <button type="button" onClick={onClose} className="px-4 py-2 bg-gray-300 rounded">Cancel</button>
            <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded">Save</button>
          </div>
        </form>
      </div>
    </div>
  );
}
