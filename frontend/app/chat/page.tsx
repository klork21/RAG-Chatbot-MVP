import { ApiKeyPanel } from "../../components/ApiKeyPanel";
import { ChatWindow } from "../../components/ChatWindow";
import { LoginPanel } from "../../components/LoginPanel";

export default function ChatPage() {
  return (
    <div className="max-w-5xl mx-auto py-10 px-4 space-y-6">
      <h1 className="text-3xl font-bold">Chat</h1>
      <div className="grid md:grid-cols-3 gap-6">
        <div className="space-y-4">
          <LoginPanel />
          <ApiKeyPanel />
        </div>
        <div className="md:col-span-2">
          <ChatWindow />
        </div>
      </div>
    </div>
  );
}
