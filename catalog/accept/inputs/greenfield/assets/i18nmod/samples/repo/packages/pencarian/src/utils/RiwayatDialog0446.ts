// pencarian/utils/RiwayatDialog0446.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push(t('pencarian.dialog.title'));
  lines.push(t("pencarian.empty.caption"));
  lines.push(t('pencarian.form.label'));
  return lines;
}

