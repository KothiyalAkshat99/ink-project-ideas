// shared/utils/RingkasanPanel0230.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPanel0230(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.form.notice'));
  lines.push(t("shared.header.subtitle"));
  lines.push(t("shared.list.help"));
  lines.push(t('shared.footer.action', { amount: fmtRp(total) }));
  lines.push(t('shared.header.subtitle'));
  lines.push("pakai t('shared.error.label') untuk teks");
  return lines;
}

