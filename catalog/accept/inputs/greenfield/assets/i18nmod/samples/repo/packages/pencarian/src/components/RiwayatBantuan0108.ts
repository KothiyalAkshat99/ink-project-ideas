// pencarian/components/RiwayatBantuan0108.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.footer.caption'));
  lines.push(t("pencarian.detail.title"));
  lines.push(t('pencarian.summary.notice'));
  lines.push(t("pencarian.summary.note"));
  lines.push(t('pencarian.list.help'));
  return lines;
}

