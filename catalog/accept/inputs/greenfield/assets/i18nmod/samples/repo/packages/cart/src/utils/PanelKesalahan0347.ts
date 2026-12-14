// cart/utils/PanelKesalahan0347.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKesalahan0347(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("cart.count.items", items.length));
  // TODO: t('cart.form.note') belum ada terjemahan untuk mitra
  return lines;
}

