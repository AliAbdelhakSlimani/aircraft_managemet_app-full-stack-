//import Link from "next/link"
//import { Button } from "@/app/components/ui/button"
import {EditProfile} from "./EditProfile"

export default function EditProfilePage() {
  return (
    <div className="relative flex justify-center items-center min-h-screen bg-gray-100 overflow-x-hidden">
      {/* Bouton Home en haut à gauche */}
      

      {/* Formulaire de modif-profile */}
      <EditProfile />
    </div>
  )
}
