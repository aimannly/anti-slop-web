<template>
  <section class="rounded-md border border-slate-200 bg-white p-5 text-slate-900">
    <h2 class="text-base font-semibold">Webhook retry policy</h2>
    <p class="mt-1 text-sm text-slate-600">Failed HTTP deliveries retry up to 5 times with exponential backoff.</p>
    <form @submit.prevent="savePolicy">
      <label for="timeout-ms" class="block text-sm font-medium">Timeout (ms)</label>
      <input id="timeout-ms" v-model="timeoutMs" type="number" class="mt-1 rounded border px-3 py-1.5" />
      <button type="submit" class="mt-3 rounded bg-slate-900 px-4 py-2 text-sm text-white focus-visible:outline">
        Save retry settings
      </button>
    </form>
  </section>
</template>
