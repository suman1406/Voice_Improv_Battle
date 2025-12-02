import { Button } from '@/components/livekit/button';

function SpotlightIcon() {
  return (
    <svg
      width="80"
      height="80"
      viewBox="0 0 80 80"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className="mb-6 animate-pulse"
    >
      <circle cx="40" cy="40" r="35" fill="url(#spotlight-gradient)" opacity="0.3" />
      <path
        d="M40 10 L45 25 L60 20 L48 35 L65 40 L48 45 L60 60 L45 55 L40 70 L35 55 L20 60 L32 45 L15 40 L32 35 L20 20 L35 25 Z"
        fill="url(#star-gradient)"
      />
      <defs>
        <radialGradient id="spotlight-gradient">
          <stop offset="0%" stopColor="#FFD700" />
          <stop offset="100%" stopColor="#FF6B00" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="star-gradient" x1="40" y1="10" x2="40" y2="70">
          <stop offset="0%" stopColor="#FFD700" />
          <stop offset="100%" stopColor="#FFA500" />
        </linearGradient>
      </defs>
    </svg>
  );
}

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div ref={ref} className="relative h-screen overflow-hidden">
      {/* Animated background with stage curtain effect */}
      <div className="absolute inset-0 bg-gradient-to-b from-purple-900 via-red-900 to-black">
        {/* Spotlight effects */}
        <div className="absolute top-0 left-1/4 w-64 h-64 bg-yellow-500/20 rounded-full blur-3xl animate-pulse" />
        <div className="absolute top-0 right-1/4 w-64 h-64 bg-orange-500/20 rounded-full blur-3xl animate-pulse delay-1000" />
        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-96 h-96 bg-red-500/10 rounded-full blur-3xl" />
      </div>

      {/* Stage curtain borders */}
      <div className="absolute top-0 left-0 w-32 h-full bg-gradient-to-r from-red-900 to-transparent opacity-80" />
      <div className="absolute top-0 right-0 w-32 h-full bg-gradient-to-l from-red-900 to-transparent opacity-80" />

      <section className="relative z-10 flex flex-col items-center justify-center h-full text-center px-4">
        <SpotlightIcon />

        <h1 className="text-6xl md:text-7xl font-black mb-4 bg-gradient-to-r from-yellow-400 via-orange-500 to-red-500 bg-clip-text text-transparent animate-pulse">
          IMPROV BATTLE
        </h1>

        <p className="text-xl md:text-2xl font-bold text-yellow-300 mb-2 tracking-wide">
          LIVE VOICE GAME SHOW
        </p>

        <p className="text-lg text-gray-300 max-w-prose mb-8 leading-relaxed">
          Step into the spotlight and face off against our witty AI host!<br />
          Three improv scenarios. One player. Unlimited creativity.
        </p>

        <div className="relative group">
          {/* Button glow effect */}
          <div className="absolute -inset-1 bg-gradient-to-r from-yellow-400 to-orange-600 rounded-lg blur opacity-75 group-hover:opacity-100 transition duration-300 animate-pulse" />
          <Button 
            variant="primary" 
            size="lg" 
            onClick={onStartCall} 
            className="relative w-72 h-14 text-xl font-bold bg-gradient-to-r from-yellow-500 to-orange-600 hover:from-yellow-400 hover:to-orange-500 text-black shadow-2xl"
          >
            {startButtonText}
          </Button>
        </div>

        <p className="mt-8 text-sm text-gray-400 italic">
          Are you ready to perform under pressure?
        </p>
      </section>

      <div className="absolute bottom-5 left-0 flex w-full items-center justify-center z-20">
        <p className="text-gray-400 text-xs md:text-sm">
          Powered by{' '}
          <a
            target="_blank"
            rel="noopener noreferrer"
            href="https://docs.livekit.io/agents/start/voice-ai/"
            className="underline text-yellow-400 hover:text-yellow-300"
          >
            LiveKit Voice AI
          </a>
          {' '}& Murf Falcon TTS
        </p>
      </div>
    </div>
  );
};
