// shared/pages/RingkasanBanner0241.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBanner0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.error.help'));
  lines.push(t("shared.detail.subtitle", { amount: fmtRp(total) }));
  return lines;
}

