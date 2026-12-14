// pengiriman/utils/InfoRiwayat0188.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRiwayat0188(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.hint'));
  // TODO: t('pengiriman.summary.note') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.caption'));
  lines.push(t('pengiriman.error.caption'));
  lines.push(t('pengiriman.footer.action'));
  lines.push(t('pengiriman.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.note'));
  return lines;
}

