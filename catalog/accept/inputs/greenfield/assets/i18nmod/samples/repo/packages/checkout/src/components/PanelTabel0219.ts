// checkout/components/PanelTabel0219.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTabel0219(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.dialog.help') untuk teks");
  lines.push(t('checkout.empty.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.subtitle'));
  return lines;
}

