import { AdminDashboard } from "../../components/AdminDashboard";
import { ApiKeyPanel } from "../../components/ApiKeyPanel";
import { LoginPanel } from "../../components/LoginPanel";

export default function AdminPage() {
  return (
    <div className="max-w-5xl mx-auto py-10 px-4 space-y-6">
      <h1 className="text-3xl font-bold">Admin Dashboard</h1>
      <div className="grid gap-6 md:grid-cols-3">
        <div className="space-y-4">
          <LoginPanel />
          <ApiKeyPanel />
        </div>
        <div className="md:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-6">
          <AdminDashboard />
        </div>
      </div>
    </div>
  );
}
