// checkout/utils/CatatanInfo0329.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanInfo0329(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.title'));
  lines.push(t('checkout.header.label'));
  lines.push(t('checkout.header.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.empty.action') untuk teks");
  lines.push(t('checkout.error.notice'));
  return lines;
}

