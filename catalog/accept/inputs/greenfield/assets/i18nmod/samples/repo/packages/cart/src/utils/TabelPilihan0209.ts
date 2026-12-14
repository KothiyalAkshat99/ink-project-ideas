// cart/utils/TabelPilihan0209.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0209(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.title', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.footer.cta') untuk teks");
  // TODO: t('cart.empty.hint') belum ada terjemahan untuk mitra
  return lines;
}

