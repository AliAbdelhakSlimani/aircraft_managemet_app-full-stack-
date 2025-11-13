export default function Footer() {
  return (
    <footer className="bg-gray-50 py-6 mt-12 border-t">
      <div className="max-w-7xl mx-auto text-center text-gray-600 text-sm">
        © {new Date().getFullYear()} AirFleet Manager — All rights reserved.
      </div>
    </footer>
  );
}
