// pencarian/components/RiwayatPanel0090.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0090(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.help'));
  lines.push(t('pencarian.header.caption', { amount: fmtRp(total) }));
  lines.push(t("pencarian.list.help"));
  lines.push(t('pencarian.banner.caption'));
  lines.push(t('pencarian.form.label'));
  return lines;
}

