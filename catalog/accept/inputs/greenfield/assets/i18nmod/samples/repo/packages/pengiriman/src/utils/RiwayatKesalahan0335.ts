// pengiriman/utils/RiwayatKesalahan0335.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0335(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t('pengiriman.footer.note', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.error.subtitle"));
  lines.push(t('pengiriman.list.title', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.label', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.error.label') belum ada terjemahan untuk mitra
  return lines;
}

