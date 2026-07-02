import http from './http'

export interface CommentItem {
  id: number
  content: string
  user_id: number
  username: string | null
  material_id: number
  parent_id: number | null
  created_at: string
  replies: CommentItem[]
}

export function listComments(materialId: number): Promise<CommentItem[]> {
  return http.get(`/materials/${materialId}/comments`).then((r) => r.data)
}

export function createComment(
  content: string,
  materialId: number,
  parentId?: number
): Promise<CommentItem> {
  return http.post('/comments', {
    content,
    material_id: materialId,
    parent_id: parentId || null,
  }).then((r) => r.data)
}

export function deleteComment(id: number): Promise<void> {
  return http.delete(`/comments/${id}`)
}
