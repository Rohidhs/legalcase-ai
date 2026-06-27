import { AuthLayout } from "@/components/auth/auth-layout";
import { RegisterForm } from "@/components/auth/register-form";

export default function RegisterPage() {
  return (
    <AuthLayout title="Create your account" subtitle="Start organizing your case in a few minutes.">
      <RegisterForm />
    </AuthLayout>
  );
}
