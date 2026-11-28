import React, { useEffect, useRef, useState } from "react";
import { api } from "./services/api";
import { LANGUAGES, TRANSLATIONS } from "./i18n/translations";

export default function VoiceAssistant({
  language,
  onLanguageChange,
  onVoiceAction,
  sessionId,
}) {
  const t = TRANSLATIONS[language]?.voice || TRANSLATIONS.en.voice;
  const SpeechRecognition =
    typeof window !== "undefined"
      ? window.SpeechRecognition || window.webkitSpeechRecognition
      : null;

  const [messages, setMessages] = useState([
    { id: "welcome", sender: "bot", text: t.welcome, recognized: true },
  ]);
  const [inputText, setInputText] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [workflowState, setWorkflowState] = useState({ step: "idle", slots: {} });
  const [suggestions, setSuggestions] = useState([
    "I want to transfer my domain to Ravi.",
    "Show pending transfers",
    "Open verification",
  ]);

  const recognitionRef = useRef(null);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 1 && prev[0].id === "welcome") {
        return [{ id: "welcome", sender: "bot", text: t.welcome, recognized: true }];
      }
      return prev;
    });
  }, [language, t.welcome]);

  const speak = (text, langCode) => {
    if (!ttsEnabled || typeof window === "undefined" || !window.speechSynthesis) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      const langObj = LANGUAGES.find((l) => l.code === langCode) || LANGUAGES[0];
      utterance.lang = langObj.speechCode;
      utterance.rate = 0.98;
      window.speechSynthesis.speak(utterance);
    } catch {
      // ignore synthesis errors on unsupported browsers
    }
  };

  const submitCommand = async (rawText, confidence = null) => {
    const trimmed = rawText.trim();
    if (!trimmed && confidence === null) return;

    const userDisplay = trimmed || "[Unclear audio input]";
    setMessages((prev) => [
      ...prev,
      { id: `u-${Date.now()}`, sender: "user", text: userDisplay },
    ]);
    setInputText("");
    setIsSending(true);

    try {
      const res = await api.sendVoiceTurn({
        session_id: sessionId,
        text: trimmed,
        language,
        confidence,
      });

      setWorkflowState({ step: res.step, slots: res.slots || {} });
      if (Array.isArray(res.suggestions) && res.suggestions.length > 0) {
        setSuggestions(res.suggestions);
      }

      setMessages((prev) => [
        ...prev,
        {
          id: `b-${Date.now()}`,
          sender: "bot",
          text: res.reply,
          recognized: res.recognized,
        },
      ]);

      speak(res.reply, res.language || language);

      if (res.action && onVoiceAction) {
        onVoiceAction(res.action);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          sender: "bot",
          text: `Voice service error: ${err.message}`,
          recognized: false,
        },
      ]);
    } finally {
      setIsSending(false);
    }
  };

  const toggleMic = () => {
    if (!SpeechRecognition) return;
    if (isListening && recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
      return;
    }

    const recognition = new SpeechRecognition();
    const langObj = LANGUAGES.find((l) => l.code === language) || LANGUAGES[0];
    recognition.lang = langObj.speechCode;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => setIsListening(true);
    recognition.onerror = (event) => {
      setIsListening(false);
      if (event.error === "no-speech" || event.error === "audio-capture") {
        submitCommand("unclear", 0.15);
      }
    };
    recognition.onend = () => setIsListening(false);
    recognition.onresult = (event) => {
      const result = event.results[0][0];
      submitCommand(result.transcript, result.confidence);
    };

    recognitionRef.current = recognition;
    recognition.start();
  };

  const handleReset = async () => {
    await api.resetVoiceSession(sessionId);
    setWorkflowState({ step: "idle", slots: {} });
    setMessages([{ id: `r-${Date.now()}`, sender: "bot", text: t.welcome, recognized: true }]);
    setSuggestions([
      "I want to transfer my domain to Ravi.",
      "Show pending transfers",
      "Open verification",
    ]);
  };

  return (
    <aside className="voice-panel" aria-label="Voice Assistant">
      <div className="voice-header">
        <div>
          <div className="voice-title-row">
            <span className="voice-dot" />
            <h3>{t.title}</h3>
          </div>
          <p className="voice-subtitle">{t.subtitle}</p>
        </div>
        <button
          type="button"
          className={`btn-pill ${ttsEnabled ? "active" : ""}`}
          onClick={() => setTtsEnabled((v) => !v)}
          title="Toggle voice responses"
        >
          {ttsEnabled ? t.ttsOn : t.ttsOff}
        </button>
      </div>

      <div className="voice-lang-row">
        {LANGUAGES.map((lang) => (
          <button
            key={lang.code}
            type="button"
            className={`lang-chip ${language === lang.code ? "selected" : ""}`}
            onClick={() => onLanguageChange(lang.code)}
          >
            {lang.native}
          </button>
        ))}
        <button type="button" className="btn-link-sm" onClick={handleReset}>
          {t.reset}
        </button>
      </div>

      <div className="voice-state-bar">
        <span className="state-badge">
          Workflow: <strong>{workflowState.step.replace("_", " ")}</strong>
        </span>
        {workflowState.slots?.asset_name && (
          <span className="slot-pill">Asset: {workflowState.slots.asset_name}</span>
        )}
        {workflowState.slots?.recipient_name && (
          <span className="slot-pill">To: {workflowState.slots.recipient_name}</span>
        )}
      </div>

      <div className="voice-chat" role="log" aria-live="polite">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-bubble ${msg.sender} ${msg.recognized === false ? "warn" : ""}`}
          >
            <span className="chat-role">{msg.sender === "user" ? "You" : "DigiTrust"}</span>
            <p>{msg.text}</p>
          </div>
        ))}
        <div ref={chatEndRef} />
      </div>

      <div className="voice-suggestions">
        {suggestions.map((s) => (
          <button
            key={s}
            type="button"
            className="suggestion-chip"
            onClick={() => submitCommand(s, 0.95)}
            disabled={isSending}
          >
            {s}
          </button>
        ))}
        <button
          type="button"
          className="suggestion-chip warn"
          onClick={() => submitCommand("uhh...", 0.2)}
          disabled={isSending}
        >
          {t.simulateUnclear}
        </button>
      </div>

      <div className="voice-controls">
        {SpeechRecognition ? (
          <button
            type="button"
            className={`mic-btn ${isListening ? "listening" : ""}`}
            onClick={toggleMic}
            disabled={isSending}
          >
            <span className="mic-icon">{isListening ? "⏹" : "🎙️"}</span>
            <span>{isListening ? t.micStop : t.micStart}</span>
          </button>
        ) : (
          <div className="fallback-banner">{t.unsupported}</div>
        )}

        <form
          className="voice-text-form"
          onSubmit={(e) => {
            e.preventDefault();
            submitCommand(inputText, 0.98);
          }}
        >
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder={t.placeholder}
            aria-label="Voice command text fallback"
          />
          <button type="submit" className="btn-primary" disabled={isSending || !inputText.trim()}>
            {t.send}
          </button>
        </form>
      </div>
    </aside>
  );
}
