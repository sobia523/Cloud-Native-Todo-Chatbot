const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || '/api';

/**
 * Service for communicating with the chat API backend
 */

interface ChatResponse {
  response: string;
  conversation_id: number;
  tool_calls: Array<any>;
  metadata: {
    processing_time_ms: number;
    model_used: string;
  };
}

/**
 * Sends a message to the chat API
 * @param message The user's message
 * @param userId The ID of the authenticated user
 * @param conversationId Optional conversation ID (creates new if not provided)
 * @returns Promise resolving to the API response
 */
export const sendMessageToChatAPI = async (
  message: string,
  userId: string,
  conversationId?: number | null
): Promise<ChatResponse> => {
  // Check if API_BASE_URL ends with /api, if so, we don't need to append /api again
  // But the variable in .env.local is http://.../api
  // And the previous code used /api/...
  // So we just join them. using API_BASE_URL + /...

  const response = await fetch(`${API_BASE_URL}/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${typeof window !== 'undefined' ? localStorage.getItem('auth-token') || '' : ''}`, // Get token from auth context
    },
    body: JSON.stringify({
      message,
      conversation_id: conversationId || undefined,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || errorData.message || `HTTP error! status: ${response.status}`);
  }

  const data: ChatResponse = await response.json();
  return data;
};

/**
 * Gets a list of conversations for the user
 * @param userId The ID of the authenticated user
 * @returns Promise resolving to the list of conversations
 */
export const getUserConversations = async (userId: string) => {
  const response = await fetch(`${API_BASE_URL}/users/${userId}/conversations`, {
    headers: {
      'Authorization': `Bearer ${typeof window !== 'undefined' ? localStorage.getItem('auth-token') || '' : ''}`,
    },
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  return response.json();
};

/**
 * Gets messages for a specific conversation
 * @param conversationId The ID of the conversation
 * @returns Promise resolving to the messages in the conversation
 */
export const getConversationMessages = async (conversationId: number) => {
  const response = await fetch(`${API_BASE_URL}/conversations/${conversationId}/messages`, {
    headers: {
      'Authorization': `Bearer ${typeof window !== 'undefined' ? localStorage.getItem('auth-token') || '' : ''}`,
    },
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  return response.json();
};