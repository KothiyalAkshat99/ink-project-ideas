// pencarian/components/DaftarBanner0363.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBanner0363(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.title", { amount: fmtRp(total) }));
  return lines;
}

