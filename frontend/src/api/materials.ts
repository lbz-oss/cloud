import http from './http'

export interface MaterialItem {
  id: number
  title: string
  description: string | null
  file_url: string
  file_size: number | null
  download_count: number
  uploader_id: number
  uploader_name: string | null
  created_at: string
}

export interface MaterialListResponse {
  items: MaterialItem[]
  total: number
  page: number
  size: number
}

export function listMaterials(params: {
  page?: number
  size?: number
  keyword?: string
}): Promise<MaterialListResponse> {
  return http.get('/materials', { params }).then((r) => r.data)
}

export function getMaterial(id: number): Promise<MaterialItem> {
  return http.get(`/materials/${id}`).then((r) => r.data)
}

export function uploadMaterial(
  title: string,
  description: string,
  file: File
): Promise<MaterialItem> {
  const form = new FormData()
  form.append('title', title)
  form.append('description', description)
  form.append('file', file)
  return http.post('/materials', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }).then((r) => r.data)
}

export function incrementDownload(id: number): Promise<{ download_count: number }> {
  return http.post(`/materials/${id}/download`).then((r) => r.data)
}

export function deleteMaterial(id: number): Promise<void> {
  return http.delete(`/materials/${id}`)
}
