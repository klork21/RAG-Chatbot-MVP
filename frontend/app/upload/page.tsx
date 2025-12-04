import { ApiKeyPanel } from "../../components/ApiKeyPanel";
import { LoginPanel } from "../../components/LoginPanel";
import { UploadForm } from "../../components/UploadForm";

export default function UploadPage() {
  return (
    <div className="max-w-3xl mx-auto py-10 px-4 space-y-6">
      <h1 className="text-3xl font-bold">Dokument Upload</h1>
      <p className="text-slate-300">Lade PDFs, DOCX oder TXT hoch und lasse sie einbetten.</p>
      <div className="grid gap-6 md:grid-cols-2">
        <div className="space-y-4">
          <LoginPanel />
          <ApiKeyPanel />
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
          <h2 className="text-xl font-semibold">Upload</h2>
          <UploadForm />
        </div>
      </div>
    </div>
  );
}
