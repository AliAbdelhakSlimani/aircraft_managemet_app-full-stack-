import Navbar from "./components/layout/navbar";
import Hero from "./components/layout/hero";
import Footer from "./components/layout/footer";
import FeatureCard from "./components/cards/feature-card";
import { Plane, Radar, Users, Wrench } from "lucide-react";

export default function HomePage() {
  const features = [
    {
      title: "Aircraft Tracking",
      description: "Monitor all your commercial, cargo, and private aircrafts in real time.",
      icon: <Plane />,
    },
    {
      title: "Sensor Monitoring",
      description: "Access live sensor data from engines, altimeters, and GPS devices.",
      icon: <Radar />,
    },
    {
      title: "Crew Management",
      description: "Assign pilots, engineers, and maintenance crews efficiently.",
      icon: <Users />,
    },
    {
      title: "Maintenance Scheduling",
      description: "Plan and automate maintenance cycles to reduce downtime.",
      icon: <Wrench />,
    },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <Hero />
      <section id="features" className="max-w-7xl mx-auto px-6 py-16">
        <h2 className="text-3xl font-bold text-center mb-10 text-gray-800">
          Key Features
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((f, i) => (
            <FeatureCard key={i} {...f} />
          ))}
        </div>
      </section>
      <Footer />
    </div>
  );
}
