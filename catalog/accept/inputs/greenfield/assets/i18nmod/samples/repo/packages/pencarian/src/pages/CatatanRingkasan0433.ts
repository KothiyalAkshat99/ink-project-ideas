// pencarian/pages/CatatanRingkasan0433.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0433(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pencarian.error.help"));
  lines.push(t('pencarian.error.notice', { amount: fmtRp(total) }));
  lines.push(t("pencarian.detail.title"));
  lines.push(t('pencarian.form.action'));
  lines.push(t('pencarian.list.subtitle'));
  lines.push(t('pencarian.form.subtitle'));
  lines.push("pakai t('pencarian.list.action') untuk teks");
  return lines;
}

