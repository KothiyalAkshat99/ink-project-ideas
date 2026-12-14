// pencarian/utils/InfoPilihan0092.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPilihan0092(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.footer.help", { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t("pencarian.empty.title", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.empty.title'));
  lines.push(t('pencarian.header.help'));
  return lines;
}

