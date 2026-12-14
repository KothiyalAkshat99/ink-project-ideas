// shared/utils/FormulirBantuan0398.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBantuan0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.help', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.hint'));
  lines.push(t("shared.banner.help"));
  lines.push("pakai t('shared.list.caption') untuk teks");
  lines.push(t('shared.dialog.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

