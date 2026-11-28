import { useState } from "react";
import { API_URL } from "./config";
import toast from "react-hot-toast";

const ForgotPassword = () => {
    const [email, setEmail] = useState("");
    const [sending, setSending] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();

        const cleanEmail = email.trim();
        if (!cleanEmail) {
            toast.error("Please enter your email address.");
            return;
        }

        setSending(true);

        try {
            let response;
            let data = {};

            for (let attempt = 1; attempt <= 5; attempt += 1) {
                try {
                    response = await fetch(`${API_URL}/api/password-reset/`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ email: cleanEmail })
                    });
                    data = await response.json().catch(() => ({}));
                    if ([502, 503, 504].includes(response.status) && attempt < 5) {
                        await new Promise(resolve => setTimeout(resolve, 3000));
                        continue;
                    }
                    break;
                } catch (error) {
                    if (attempt === 5) throw error;
                    await new Promise(resolve => setTimeout(resolve, 3000));
                }
            }

            if ([502, 503, 504].includes(response.status)) {
                throw new Error("The server is temporarily unavailable. Please wait a few minutes and try again.");
            }

            if (!response.ok) {
                const serverMessage = data?.email
                    ? (Array.isArray(data.email) ? data.email.join(" ") : data.email)
                    : data?.error || data?.detail;

                throw new Error(serverMessage || "Unable to send the reset link. Please try again.");
            }

            toast.success(data.message || "If that email exists, a reset link has been sent.");
            setEmail("");
        } catch (error) {
            if (error instanceof TypeError || error.message === "Failed to fetch") {
                toast.error("The server is temporarily unavailable or starting up. Please wait a moment and try again.");
            } else {
                toast.error(error.message || "Unable to send the reset link. Please try again.");
            }
        } finally {
            setSending(false);
        }
    };

    return (
        <div className="login-container">
            <h2>Forgot Password</h2>
            <form onSubmit={handleSubmit}>
                <input
                    type="email"
                    required
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={sending}
                />
                <button type="submit" disabled={sending}>
                    {sending ? "Sending..." : "Send Reset Link"}
                </button>
            </form>
        </div>
    );
};

export default ForgotPassword;
