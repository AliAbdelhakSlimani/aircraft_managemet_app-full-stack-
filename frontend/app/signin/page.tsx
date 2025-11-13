import Link from "next/link"
import { Button } from "@/app/components/ui/button"
import { SigninForm } from "./form"

export default function SigninPage() {
  return (
    <div className="relative flex justify-center items-center min-h-screen bg-gray-100 overflow-x-hidden">
      {/* Bouton Home en haut à gauche */}
      <div className="absolute top-6 left-6">
        <Button className="flex items-center space-x-1">
          <Link href="/">
            <span>← </span>
            <span>Home</span>
          </Link>
        </Button>
      </div>

      {/* Formulaire de connexion */}
      <SigninForm />
    </div>
  )
}
