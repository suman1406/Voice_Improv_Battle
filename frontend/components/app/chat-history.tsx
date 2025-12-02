'use client';

import { useEffect, useState } from 'react';
import { cn } from '@/lib/utils';

interface ChatMessage {
    role: 'user' | 'agent';
    content: string;
    timestamp?: number;
}

interface ChatHistoryProps {
    className?: string;
}

export function ChatHistory({ className }: ChatHistoryProps) {
    const [messages, setMessages] = useState<ChatMessage[]>([]);

    useEffect(() => {
        // This will be populated by the backend agent's chat history
        // For now, it's a placeholder that will update when messages arrive
        // In a real implementation, you'd subscribe to LiveKit data messages
    }, []);

    return (
        <div className={cn('space-y-3', className)}>
            {messages.length === 0 ? (
                <div className="text-center text-gray-500 italic py-8">
                    Your conversation will appear here...
                </div>
            ) : (
                messages.map((msg, idx) => (
                    <div
                        key={idx}
                        className={cn(
                            'px-4 py-3 rounded-lg max-w-[80%] animate-in fade-in slide-in-from-bottom-2 duration-300',
                            msg.role === 'user'
                                ? 'ml-auto bg-blue-600 text-white'
                                : 'mr-auto bg-gray-700 text-gray-100'
                        )}
                    >
                        <div className="text-xs font-semibold mb-1 opacity-70">
                            {msg.role === 'user' ? 'You' : 'Host'}
                        </div>
                        <div className="text-sm leading-relaxed">{msg.content}</div>
                    </div>
                ))
            )}
        </div>
    );
}
