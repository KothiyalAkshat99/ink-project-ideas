// shared/components/FormulirStatus0465.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.footer.hint'));
  // TODO: t('shared.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('shared.empty.title'));
  lines.push(t("shared.list.caption"));
  lines.push(t('shared.error.cta', { amount: fmtRp(total) }));
  return lines;
}

