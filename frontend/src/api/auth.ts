import http from './http'

export interface UserBrief {
  id: number
  username: string
  email: string | null
  role: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: UserBrief
}

export function login(username: string, password: string): Promise<TokenResponse> {
  return http.post('/auth/login', { username, password }).then((r) => r.data)
}

export function register(
  username: string,
  password: string,
  email?: string
): Promise<TokenResponse> {
  return http.post('/auth/register', { username, password, email }).then((r) => r.data)
}
