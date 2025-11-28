'use client'

import Link from "next/link"
import { Button } from "@/app/components/ui/button"
import Profile from "./Profile"

export default function ProfilePage() {
  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-100 py-10 relative">

      {/* Bouton Home */}
      <div className="absolute top-6 left-6">
        <Link href="/">
          <Button className="flex items-center space-x-1">
            <span>←</span>
            <span>Home</span>
          </Button>
        </Link>
      </div>

      {/* Contenu du profil */}
      <div className="shadow-xl px-8 py-10 bg-white rounded-xl w-full max-w-md mt-10 mx-4">
        <h1 className="font-semibold text-2xl text-center mb-6">
          Profil utilisateur
        </h1>

        <Profile />
      </div>

    </div>
  );
}
