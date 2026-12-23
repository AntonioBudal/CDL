/** A biblioteca está ligada neste servidor? Uma consulta por visita; na dúvida, a entrada não aparece no menu. */
import { ref } from 'vue'
import { publicLibraryApi } from '../api/publicLibrary.ts'

const enabled = ref(false)
const turnedOff = ref(false) // só depois de o servidor dizer que está desligada
let asked = false

export function usePublicLibraryState() {
  if (!asked && typeof window !== 'undefined') {
    asked = true
    publicLibraryApi.state().then(
      (state) => { enabled.value = state.enabled; turnedOff.value = !state.enabled },
      () => { asked = false },
    )
  }
  return { enabled, turnedOff }
}
