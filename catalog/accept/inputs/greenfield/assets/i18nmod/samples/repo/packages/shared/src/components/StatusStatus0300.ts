// shared/components/StatusStatus0300.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.hint'));
  lines.push(t('shared.footer.title'));
  lines.push("pakai t('shared.list.label') untuk teks");
  // TODO: t('shared.form.note') belum ada terjemahan untuk mitra
  return lines;
}

