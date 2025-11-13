'use client'

import { Form } from './form'
import { Button } from "@/app/components/ui/button"
import Link from "next/link"

export default function SignUpPage() {
  return (
    <div className="min-h-screen flex flex-col items-center bg-indigo-100 overflow-y-auto overflow-x-hidden py-10 relative">
      
      {/* Bouton Home en haut à gauche */}
      <div className="absolute top-6 left-6">
        <Link href="/">
          <Button className="flex items-center space-x-1">
            <span>←</span>
            <span>Home</span>
          </Button>
        </Link>
      </div>

      {/* Conteneur du formulaire */}
      <div className="shadow-xl px-8 py-10 bg-white rounded-xl w-full max-w-md mt-10 mx-4">
        <h1 className="font-semibold text-2xl text-center mb-6">Create your Account</h1>

        <Form />

        <p className="text-sm text-center text-gray-600 mt-4">
          Have an account?{" "}
          <a href="/signin" className="text-blue-600 hover:underline">
            Sign in
          </a>
        </p>
      </div>
    </div>
  )
}
