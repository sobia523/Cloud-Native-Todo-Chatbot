import ChatInterface from '@/components/ChatInterface';
import dynamic from 'next/dynamic';

const ProtectedRoute = dynamic(() => import('../../components/protected-route'), { ssr: false });

const ChatPage = () => {
  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-background p-4">
        <ChatInterface />
      </div>
    </ProtectedRoute>
  );
};

export default ChatPage;