// checkout/utils/PanelBanner0392.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBanner0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.list.caption') untuk teks");
  lines.push(t('checkout.form.subtitle'));
  lines.push(t('checkout.empty.notice'));
  return lines;
}

