/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
  readonly VITE_API_TOKEN?: string
  readonly VITE_GOOGLE_CLIENT_ID?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

declare global {
  interface Window {
    google?: any
  }
  namespace google {
    namespace accounts {
      namespace id {
        interface CredentialResponse {
          credential: string
        }
        function initialize(options: { client_id: string; callback: (response: CredentialResponse) => void }): void
        function renderButton(element: HTMLElement, options: Record<string, any>): void
        function disableAutoSelect(): void
      }
    }
  }
}

export {}
