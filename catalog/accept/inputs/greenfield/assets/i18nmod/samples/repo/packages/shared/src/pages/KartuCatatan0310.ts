// shared/pages/KartuCatatan0310.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuCatatan0310(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.form.note') untuk teks");
  lines.push(t('shared.form.label'));
  lines.push(t('shared.empty.title'));
  // TODO: t('shared.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t ("shared.footer.notice"));
  return lines;
}

