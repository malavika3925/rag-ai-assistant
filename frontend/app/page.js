'use client'
import { useState } from "react";

export default function Home() {
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);

  const uploadPDF = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setDocuments((prev) => [...prev, { filename: data.filename, chunks: data.chunks_created }]);
      alert(`✅ ${data.filename} uploaded! ${data.chunks_created} chunks created.`);
    } catch {
      alert("❌ Upload failed. Make sure your backend is running.");
    }
    setUploading(false);
  };

  const askQuestion = async () => {
    if (!question.trim()) return;
    const userMessage = { role: "user", text: question };
    setMessages((prev) => [...prev, userMessage]);
    setQuestion("");
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      const aiMessage = {
        role: "ai",
        text: data.answer,
        sources: data.sources,
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch {
      setMessages((prev) => [...prev, { role: "ai", text: "❌ Error connecting to backend." }]);
    }
    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") askQuestion();
  };

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Left Panel */}
      <div className="w-72 bg-white border-r border-gray-200 flex flex-col p-4 gap-4">
        <div>
          <h1 className="text-xl font-bold text-purple-700">📄 RAG Assistant</h1>
          <p className="text-xs text-gray-400 mt-1">Upload PDFs and chat with them</p>
        </div>

        <label className="cursor-pointer bg-purple-600 hover:bg-purple-700 text-white text-sm font-medium py-2 px-4 rounded-lg text-center transition">
          {uploading ? "Uploading..." : "⬆ Upload PDF"}
          <input type="file" accept=".pdf" className="hidden" onChange={uploadPDF} disabled={uploading} />
        </label>

        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase mb-2">Uploaded Documents</p>
          {documents.length === 0 ? (
            <p className="text-xs text-gray-400 italic">No documents yet</p>
          ) : (
            documents.map((doc, i) => (
              <div key={i} className="bg-purple-50 border border-purple-100 rounded-lg p-2 mb-2">
                <p className="text-sm font-medium text-purple-800 truncate">{doc.filename}</p>
                <p className="text-xs text-gray-400">{doc.chunks} chunks</p>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Right Panel - Chat */}
      <div className="flex flex-col flex-1">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center text-gray-400">
              <p className="text-4xl mb-3">🤖</p>
              <p className="text-lg font-medium">Upload a PDF and start asking questions!</p>
              <p className="text-sm mt-1">Your AI will answer from the document</p>
            </div>
          )}
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-2xl rounded-2xl px-4 py-3 ${msg.role === "user" ? "bg-purple-600 text-white" : "bg-white border border-gray-200 text-gray-800"}`}>
                <p className="text-sm leading-relaxed">{msg.text}</p>
                {msg.sources && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {msg.sources.map((src, j) => (
                      <span key={j} className="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full">
                        📄 Page {src.page + 1}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 rounded-2xl px-4 py-3">
                <p className="text-sm text-gray-400">Thinking...</p>
              </div>
            </div>
          )}
        </div>

        {/* Input */}
        <div className="p-4 bg-white border-t border-gray-200 flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about your document..."
            className="flex-1 border border-gray-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-purple-400"
          />
          <button
            onClick={askQuestion}
            disabled={loading}
            className="bg-purple-600 hover:bg-purple-700 text-white px-5 py-2 rounded-xl text-sm font-medium transition disabled:opacity-50"
          >
            {loading ? "..." : "Send"}
          </button>
        </div>
      </div>
    </div>
  );
}