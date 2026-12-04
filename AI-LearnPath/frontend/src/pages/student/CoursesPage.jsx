import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, BookOpen, Sparkles, FileText, Trophy, Zap, FlaskConical, Dna, ArrowRight } from 'lucide-react';
import CourseCard from '../../components/learning/CourseCard';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import { courseService } from '../../services/courseService';

export default function CoursesPage() {
  const navigate = useNavigate();
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [difficulty, setDifficulty] = useState('all');
  const [selectedSubject, setSelectedSubject] = useState('all');

  const DEFAULT_PHYSICS_COURSE = {
    id: 57,
    title: 'NEET (UG) 2026 Physics: Expanded Study Guide',
    description: 'Units 1 to 20 · Basics to depth · Diagrams · Worked examples · MCQs with solutions · Quick revision (Based on NMC/UGMEB syllabus notified 22-12-2025). Full study guide in PDF format.',
    category: 'Physics',
    difficulty: 'intermediate',
    pdf_url: '/materials/NEET_UG_2026_Physics_Expanded_Study_Guide.pdf',
    format: 'PDF',
    pages: 76,
    topics_count: 20,
    duration_hours: 45
  };

  const DEFAULT_CHEMISTRY_COURSE = {
    id: 58,
    title: 'NEET (UG) 2026 Chemistry: Expanded Study Guide',
    description: 'Units 1 to 20 · Physical, Inorganic and Organic Chemistry · In-depth theory · Worked examples · MCQs with solutions · Quick revision (Based on NMC/NTA syllabus notified 22-12-2025). Full study guide in PDF format.',
    category: 'Chemistry',
    difficulty: 'intermediate',
    pdf_url: '/materials/NEET_UG_2026_Chemistry_Expanded_Study_Guide.pdf',
    format: 'PDF',
    pages: 111,
    topics_count: 20,
    duration_hours: 60
  };

  const DEFAULT_BIOLOGY_COURSE = {
    id: 59,
    title: 'NEET (UG) 2026 Biology: Complete Study Guide',
    description: 'Units 1 to 10 · Basics to Depth · Diagrams, comparison tables, worked examples, NEET traps, mnemonics and practice questions with explanations. Full study guide in PDF format.',
    category: 'Biology',
    difficulty: 'intermediate',
    pdf_url: '/materials/NEET_UG_2026_Biology_Complete_Study_Guide.pdf',
    format: 'PDF',
    pages: 84,
    topics_count: 10,
    duration_hours: 50
  };

  const BIOLOGY_UNIT_COURSES = [
    {
      id: 101,
      title: 'Biology Unit 1: Diversity in Living World',
      description: 'The Living World, Biological Classification (Five Kingdoms, Viruses, Viroids, Lichens), Plant Kingdom & Animal Kingdom.',
      category: 'Biology',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_1.pdf',
      format: 'PDF',
      pages: 12,
      unit_label: 'Unit 1',
      topics_count: 4,
      duration_hours: 6,
    },
    {
      id: 102,
      title: 'Biology Unit 2: Structural Organisation in Animals and Plants',
      description: 'Morphology & Anatomy of Flowering Plants, Five Key Plant Families (Malvaceae, Cruciferae, Leguminosae, Compositae, Gramineae), Animal Tissues & Frog Anatomy.',
      category: 'Biology',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_2.pdf',
      format: 'PDF',
      pages: 9,
      unit_label: 'Unit 2',
      topics_count: 3,
      duration_hours: 5,
    },
    {
      id: 103,
      title: 'Biology Unit 3: Cell Structure and Function',
      description: 'Cell — The Unit of Life (Prokaryotic/Eukaryotic, Endomembrane System), Biomolecules & Enzymes, and Cell Cycle & Cell Division (Mitosis & Meiosis).',
      category: 'Biology',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_3.pdf',
      format: 'PDF',
      pages: 8,
      unit_label: 'Unit 3',
      topics_count: 3,
      duration_hours: 5,
    },
    {
      id: 104,
      title: 'Biology Unit 4: Plant Physiology',
      description: 'Photosynthesis in Higher Plants (Z-Scheme, C3/C4, Photorespiration), Respiration in Plants (Glycolysis, TCA, ETS, RQ), and Plant Growth & Development (PGRs).',
      category: 'Biology',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_4.pdf',
      format: 'PDF',
      pages: 9,
      unit_label: 'Unit 4',
      topics_count: 3,
      duration_hours: 5,
    },
    {
      id: 105,
      title: 'Biology Unit 5: Human Physiology',
      description: 'Breathing & Exchange of Gases, Body Fluids & Circulation, Excretion, Locomotion & Movement, Neural Control & Coordination, and Chemical Coordination.',
      category: 'Biology',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_5.pdf',
      format: 'PDF',
      pages: 10,
      unit_label: 'Unit 5',
      topics_count: 6,
      duration_hours: 7,
    },
    {
      id: 106,
      title: 'Biology Unit 6: Reproduction',
      description: 'Sexual Reproduction in Flowering Plants (Double Fertilisation), Human Reproduction (Gametogenesis, Menstrual Cycle), and Reproductive Health (ART, Contraception).',
      category: 'Biology',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_6.pdf',
      format: 'PDF',
      pages: 8,
      unit_label: 'Unit 6',
      topics_count: 3,
      duration_hours: 5,
    },
    {
      id: 107,
      title: 'Biology Unit 7: Genetics and Evolution',
      description: 'Principles of Inheritance & Variation, Molecular Basis of Inheritance (Replication, Transcription, Lac Operon, HGP), and Evolution (Hardy-Weinberg, Human Evolution).',
      category: 'Biology',
      difficulty: 'advanced',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_7.pdf',
      format: 'PDF',
      pages: 10,
      unit_label: 'Unit 7',
      topics_count: 3,
      duration_hours: 6,
    },
    {
      id: 108,
      title: 'Biology Unit 8: Biology and Human Welfare',
      description: 'Human Health and Disease (Pathogens, Immunology, HIV/AIDS, Cancer), Drug Abuse, and Microbes in Human Welfare (STP, Biogas, Biofertilisers).',
      category: 'Biology',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_8.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 8',
      topics_count: 2,
      duration_hours: 4,
    },
    {
      id: 109,
      title: 'Biology Unit 9: Biotechnology and Its Applications',
      description: 'Recombinant DNA Technology, Cloning Vectors (pBR322), PCR, Bioreactors, GM Crops (Bt Cotton, RNAi), Human Insulin, Gene Therapy, Transgenic Animals & Biopiracy.',
      category: 'Biology',
      difficulty: 'advanced',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_9.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 9',
      topics_count: 2,
      duration_hours: 4,
    },
    {
      id: 110,
      title: 'Biology Unit 10: Ecology and Environment',
      description: 'Organisms and Populations (Growth Models, Interactions), Ecosystem (Productivity, Decomposition, Ecological Pyramids), and Biodiversity & Conservation.',
      category: 'Biology',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Biology_Unit_10.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 10',
      topics_count: 3,
      duration_hours: 4,
    },
  ];

  const PHYSICS_UNIT_COURSES = [
    {
      id: 201,
      title: 'Physics Unit 1: Physics and Measurement',
      description: 'Units of measurement, SI system, Vernier calipers and screw gauge least count, significant figures, error propagation, dimensional analysis, and 30 NEET practice MCQs.',
      category: 'Physics',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_1.pdf',
      format: 'PDF',
      pages: 7,
      unit_label: 'Unit 1',
      topics_count: 5,
      duration_hours: 4,
    },
    {
      id: 202,
      title: 'Physics Unit 2: Kinematics',
      description: 'Frame of reference, motion in a straight line, uniform and non-uniform motion, relative velocity, vectors, projectile motion, and uniform circular motion.',
      category: 'Physics',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_2.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 2',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 203,
      title: 'Physics Unit 3: Laws of Motion',
      description: 'Newton’s laws of motion, impulse, conservation of linear momentum, equilibrium of concurrent forces, static and kinetic friction, and dynamics of circular motion.',
      category: 'Physics',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_3.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 3',
      topics_count: 4,
      duration_hours: 3,
    },
    {
      id: 204,
      title: 'Physics Unit 4: Work, Energy and Power',
      description: 'Work done by constant and variable forces, kinetic and potential energy, work-energy theorem, conservative forces, conservation of mechanical energy, and elastic/inelastic collisions.',
      category: 'Physics',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_4.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 4',
      topics_count: 3,
      duration_hours: 3,
    },
    {
      id: 205,
      title: 'Physics Unit 5: Rotational Motion',
      description: 'Centre of mass, torque, angular momentum and its conservation, moment of inertia, parallel and perpendicular axes theorems, and rolling motion.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_5.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 5',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 206,
      title: 'Physics Unit 6: Gravitation',
      description: 'Universal law of gravitation, acceleration due to gravity, Kepler’s laws of planetary motion, gravitational potential energy, escape velocity, and orbital velocity of satellites.',
      category: 'Physics',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_6.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 6',
      topics_count: 3,
      duration_hours: 3,
    },
    {
      id: 207,
      title: 'Physics Unit 7: Properties of Solids and Liquids',
      description: 'Elasticity, Hooke’s law, Young’s and bulk modulus, Pascal’s law, viscosity, Stokes’ law, Bernoulli’s principle, surface tension, calorimetry, and heat transfer.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_7.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 7',
      topics_count: 5,
      duration_hours: 4,
    },
    {
      id: 208,
      title: 'Physics Unit 8: Thermodynamics',
      description: 'Thermal equilibrium, zeroth, first, and second laws of thermodynamics, isothermal and adiabatic processes, heat engines, refrigerators, and Carnot cycle.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_8.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 8',
      topics_count: 3,
      duration_hours: 3,
    },
    {
      id: 209,
      title: 'Physics Unit 9: Kinetic Theory of Gases',
      description: 'Equation of state of a perfect gas, kinetic theory assumptions, RMS speed of gas molecules, degrees of freedom, law of equipartition of energy, and mean free path.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_9.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 9',
      topics_count: 3,
      duration_hours: 3,
    },
    {
      id: 210,
      title: 'Physics Unit 10: Oscillations and Waves',
      description: 'Simple harmonic motion, simple pendulum, forced oscillations and resonance, transverse and longitudinal waves, superposition, standing waves, and beats.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_10.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 10',
      topics_count: 4,
      duration_hours: 3,
    },
    {
      id: 211,
      title: 'Physics Unit 11: Electrostatics',
      description: 'Coulomb’s law, electric field and flux, Gauss’s law, electric dipole, electrostatic potential, equipotential surfaces, dielectrics, and capacitors in series and parallel.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_11.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 11',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 212,
      title: 'Physics Unit 12: Current Electricity',
      description: 'Drift velocity, Ohm’s law, electrical resistivity, series and parallel resistors, internal resistance of a cell, Kirchhoff’s laws, and Wheatstone bridge.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_12.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 12',
      topics_count: 4,
      duration_hours: 3,
    },
    {
      id: 213,
      title: 'Physics Unit 13: Magnetic Effects of Current and Magnetism',
      description: 'Biot-Savart law, Ampere’s law, Lorentz force, force between parallel current-carrying conductors, moving coil galvanometer, magnetic dipole, and para/dia/ferromagnetism.',
      category: 'Physics',
      difficulty: 'advanced',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_13.pdf',
      format: 'PDF',
      pages: 3,
      unit_label: 'Unit 13',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 218,
      title: 'Physics Unit 18: Atoms and Nuclei',
      description: 'Alpha-particle scattering, Rutherford & Bohr models, hydrogen spectral series, nuclear size and density, mass defect, binding energy curve, fission, fusion, and 50 NEET MCQs.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_18.pdf',
      format: 'PDF',
      pages: 9,
      unit_label: 'Unit 18',
      topics_count: 6,
      duration_hours: 5,
    },
    {
      id: 219,
      title: 'Physics Unit 19: Electronic Devices',
      description: 'Energy bands, intrinsic & extrinsic semiconductors, p-n junction diode, rectifiers, Zener regulator, LED, photodiode, solar cell, logic gates, and 60 NEET MCQs.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_19.pdf',
      format: 'PDF',
      pages: 15,
      unit_label: 'Unit 19',
      topics_count: 7,
      duration_hours: 6,
    },
    {
      id: 220,
      title: 'Physics Unit 20: Experimental Skills',
      description: 'All 18 prescribed NEET laboratory experiments: Vernier calipers, screw gauge, simple pendulum, Searle’s apparatus, capillary rise, Stokes’ law, resonance tube, metre bridge, optics, diodes, and 80 MCQs.',
      category: 'Physics',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Physics_Unit_20.pdf',
      format: 'PDF',
      pages: 20,
      unit_label: 'Unit 20',
      topics_count: 18,
      duration_hours: 8,
    },
  ];

  const CHEMISTRY_UNIT_COURSES = [
    {
      id: 301,
      title: 'Chemistry Unit 1: Some Basic Concepts in Chemistry',
      description: 'Matter and its nature, Dalton’s atomic theory, laws of chemical combination, mole concept, molar mass, empirical and molecular formulae, and stoichiometry.',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_1.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 1',
      topics_count: 6,
      duration_hours: 4,
    },
    {
      id: 302,
      title: 'Chemistry Unit 2: Atomic Structure',
      description: 'Electromagnetic radiation, photoelectric effect, hydrogen spectrum, Bohr model, de Broglie relation, Heisenberg uncertainty principle, quantum numbers, and orbital filling.',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_2.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 2',
      topics_count: 6,
      duration_hours: 4,
    },
    {
      id: 303,
      title: 'Chemistry Unit 3: Chemical Bonding and Molecular Structure',
      description: 'Kossel–Lewis approach, ionic and covalent bonds, lattice enthalpy, Fajan’s rule, dipole moment, VSEPR theory, hybridisation, resonance, and molecular orbital theory.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_3.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 3',
      topics_count: 6,
      duration_hours: 5,
    },
    {
      id: 304,
      title: 'Chemistry Unit 4: Chemical Thermodynamics',
      description: 'System and surroundings, state functions, first law of thermodynamics, enthalpy, heat capacity, Hess’s law, second law, entropy, and Gibbs free energy.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_4.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 4',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 305,
      title: 'Chemistry Unit 5: Solutions',
      description: 'Concentration terms, Henry’s law, Raoult’s law, ideal and non-ideal solutions, azeotropes, colligative properties, osmosis, and van’t Hoff factor.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_5.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 5',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 306,
      title: 'Chemistry Unit 6: Equilibrium',
      description: 'Dynamic and physical equilibria, Henry’s law, Kp and Kc, Le Chatelier’s principle, ionic equilibrium, pH, common ion effect, buffers, and solubility product.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_6.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 6',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 307,
      title: 'Chemistry Unit 7: Redox Reactions and Electrochemistry',
      description: 'Oxidation number, balancing redox reactions, conductance and molar conductivity, Kohlrausch’s law, Nernst equation, Gibbs energy, and batteries/fuel cells.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_7.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 7',
      topics_count: 3,
      duration_hours: 4,
    },
    {
      id: 308,
      title: 'Chemistry Unit 8: Chemical Kinetics',
      description: 'Rate of reaction, rate law, order and molecularity, integrated rate equations for zero and first order, half-life, Arrhenius equation, and collision theory.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_8.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 8',
      topics_count: 4,
      duration_hours: 3,
    },
    {
      id: 309,
      title: 'Chemistry Unit 9: Classification of Elements and Periodicity in Properties',
      description: 'Modern periodic law, s, p, d, and f-block elements, periodic trends in atomic/ionic radii, ionisation enthalpy, electron gain enthalpy, and electronegativity.',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_9.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 9',
      topics_count: 2,
      duration_hours: 3,
    },
    {
      id: 310,
      title: 'Chemistry Unit 10: p-Block Elements (Group 13 to 18)',
      description: 'General trends, inert pair effect, boron and carbon families, nitrogen and oxygen families, halogens, noble gases, and industrial processes (Haber, Ostwald, Contact).',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_10.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 10',
      topics_count: 7,
      duration_hours: 5,
    },
    {
      id: 311,
      title: 'Chemistry Unit 11: d- and f-Block Elements',
      description: 'Transition elements, 3d series properties, colour and magnetic moment, K2Cr2O7 and KMnO4 preparation and reactions, lanthanoids, actinoids, and lanthanoid contraction.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_11.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 11',
      topics_count: 5,
      duration_hours: 4,
    },
    {
      id: 312,
      title: 'Chemistry Unit 12: Co-ordination Compounds',
      description: 'Werner’s theory, ligands, denticity, chelation, IUPAC nomenclature, isomerism, valence bond theory, crystal field theory (CFT), and biological/metallurgical applications.',
      category: 'Chemistry',
      difficulty: 'advanced',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_12.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 12',
      topics_count: 6,
      duration_hours: 5,
    },
    {
      id: 313,
      title: 'Chemistry Unit 13: Purification and Characterisation of Organic Compounds',
      description: 'Crystallisation, sublimation, distillation, chromatography (TLC, Rf), Lassaigne’s qualitative analysis for N, S, halogens, P, and quantitative estimation (Liebig, Dumas, Kjeldahl, Carius).',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_13.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 13',
      topics_count: 3,
      duration_hours: 3,
    },
    {
      id: 314,
      title: 'Chemistry Unit 14: Some Basic Principles of Organic Chemistry',
      description: 'Hybridisation and shapes of carbon, IUPAC nomenclature, structural and stereoisomerism, homolytic/heterolytic fission, carbocations, carbanions, and I, E, R, H electronic effects.',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_14.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 14',
      topics_count: 6,
      duration_hours: 4,
    },
    {
      id: 315,
      title: 'Chemistry Unit 15: Hydrocarbons',
      description: 'Alkanes (conformations, free-radical halogenation), alkenes (Markovnikov, peroxide effect, ozonolysis), alkynes (acidity, hydration), and aromaticity/electrophilic substitution.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_15.pdf',
      format: 'PDF',
      pages: 6,
      unit_label: 'Unit 15',
      topics_count: 4,
      duration_hours: 5,
    },
    {
      id: 316,
      title: 'Chemistry Unit 16: Organic Compounds Containing Halogens',
      description: 'Nature of C–X bond, preparation of haloalkanes/haloarenes, SN1 vs SN2 mechanisms, Saytzeff elimination, polyhalogen compounds (chloroform, iodoform, freons, DDT).',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_16.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 16',
      topics_count: 4,
      duration_hours: 4,
    },
    {
      id: 317,
      title: 'Chemistry Unit 17: Organic Compounds Containing Oxygen',
      description: 'Alcohols (Lucas test, dehydration), phenols (Reimer–Tiemann, Kolbe), ethers (Williamson), aldehydes and ketones (aldol, Cannizzaro, Tollens’, Fehling’s), and carboxylic acids.',
      category: 'Chemistry',
      difficulty: 'advanced',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_17.pdf',
      format: 'PDF',
      pages: 10,
      unit_label: 'Unit 17',
      topics_count: 5,
      duration_hours: 6,
    },
    {
      id: 318,
      title: 'Chemistry Unit 18: Organic Compounds Containing Nitrogen',
      description: 'Amines (preparation, Gabriel phthalimide, Hofmann bromamide, basicity), Hinsberg and carbylamine tests, and diazonium salts (Sandmeyer, Gattermann, coupling reactions).',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_18.pdf',
      format: 'PDF',
      pages: 4,
      unit_label: 'Unit 18',
      topics_count: 2,
      duration_hours: 4,
    },
    {
      id: 319,
      title: 'Chemistry Unit 19: Biomolecules',
      description: 'Carbohydrates (glucose, fructose, oligosaccharides, polysaccharides), α-amino acids, protein structures and denaturation, enzymes, vitamins, nucleic acids (DNA/RNA), and hormones.',
      category: 'Chemistry',
      difficulty: 'beginner',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_19.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 19',
      topics_count: 5,
      duration_hours: 4,
    },
    {
      id: 320,
      title: 'Chemistry Unit 20: Principles Related to Practical Chemistry',
      description: 'Detection of functional groups, preparation of Mohr’s salt, potash alum, acetanilide, iodoform, titrimetry (KMnO4 vs oxalic acid/Mohr’s salt), qualitative salt analysis, and sol/kinetics experiments.',
      category: 'Chemistry',
      difficulty: 'intermediate',
      pdf_url: '/materials/NEET_UG_2026_Chemistry_Unit_20.pdf',
      format: 'PDF',
      pages: 5,
      unit_label: 'Unit 20',
      topics_count: 6,
      duration_hours: 4,
    },
  ];

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const res = await courseService.getCourses();
      const list = Array.isArray(res) ? res : (res?.data || []);
      let merged = [...list];
      if (!merged.some(c => (c.title || '').toLowerCase().includes('physics: expanded study guide'))) {
        merged.push(DEFAULT_PHYSICS_COURSE);
      }
      if (!merged.some(c => (c.title || '').toLowerCase().includes('chemistry: expanded study guide'))) {
        merged.push(DEFAULT_CHEMISTRY_COURSE);
      }
      if (!merged.some(c => (c.title || '').toLowerCase().includes('biology: complete study guide'))) {
        merged.push(DEFAULT_BIOLOGY_COURSE);
      }
      for (const unitCourse of [...PHYSICS_UNIT_COURSES, ...CHEMISTRY_UNIT_COURSES, ...BIOLOGY_UNIT_COURSES]) {
        if (!merged.some(c => (c.title || '').toLowerCase() === unitCourse.title.toLowerCase())) {
          merged.push(unitCourse);
        }
      }
      setCourses(merged);
    } catch (err) {
      console.error('Failed to load courses:', err);
      setCourses([DEFAULT_PHYSICS_COURSE, DEFAULT_CHEMISTRY_COURSE, DEFAULT_BIOLOGY_COURSE, ...PHYSICS_UNIT_COURSES, ...CHEMISTRY_UNIT_COURSES, ...BIOLOGY_UNIT_COURSES]);
    } finally {
      setLoading(false);
    }
  };

  const filtered = courses.filter(c => {
    const textMatch = !search || 
      c.title?.toLowerCase().includes(search.toLowerCase()) || 
      c.category?.toLowerCase().includes(search.toLowerCase()) ||
      c.description?.toLowerCase().includes(search.toLowerCase());
    
    const diffMatch = difficulty === 'all' || c.difficulty?.toLowerCase() === difficulty.toLowerCase();
    const subjectMatch = selectedSubject === 'all' || c.category?.toLowerCase() === selectedSubject.toLowerCase();

    return textMatch && diffMatch && subjectMatch;
  });

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8 space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 text-xs font-bold uppercase tracking-wider mb-2 border border-emerald-500/20">
            <Sparkles size={13} /> NEET (UG) 2026 Preparation Hub
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-zinc-900 dark:text-zinc-100 tracking-tight">
            Explore Courses &amp; Study Tools
          </h1>
          <p className="text-sm text-zinc-600 dark:text-zinc-400 mt-1">
            Official NMC/NTA textbook-style PDF study guides, interactive formula cheat sheets, and MCQ practice drills.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-bold px-3 py-1.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 border border-emerald-200/50 dark:border-emerald-800/40">
            {filtered.length} of {courses.length} Guides
          </span>
        </div>
      </div>

      {/* ── Separate Interactive Study Tools Suite ── */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Tool 1: Formulas */}
        <div
          onClick={() => navigate('/courses/formulas')}
          className="group p-5 rounded-2xl bg-gradient-to-br from-emerald-500/10 via-emerald-500/5 to-transparent border border-emerald-500/30 hover:border-emerald-500/60 shadow-sm hover:shadow-lg transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="w-10 h-10 rounded-xl bg-emerald-600 text-white flex items-center justify-center mb-3 shadow-md shadow-emerald-600/30 group-hover:scale-105 transition-transform">
              <FileText size={20} />
            </div>
            <h3 className="font-bold text-base text-zinc-900 dark:text-zinc-100 group-hover:text-emerald-500 transition-colors">
              Formula Cheat Sheets
            </h3>
            <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1.5 leading-relaxed">
              Curated equations, laws, and NCERT mnemonics across Physics, Chemistry, and Biology.
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-zinc-200/60 dark:border-zinc-800/80 flex items-center justify-between text-xs font-bold text-emerald-600 dark:text-emerald-400">
            <span>Explore Formulas</span>
            <ArrowRight size={14} className="group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* Tool 2: Practice Quiz */}
        <div
          onClick={() => navigate('/courses/quiz')}
          className="group p-5 rounded-2xl bg-gradient-to-br from-amber-500/10 via-amber-500/5 to-transparent border border-amber-500/30 hover:border-amber-500/60 shadow-sm hover:shadow-lg transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="w-10 h-10 rounded-xl bg-amber-500 text-white flex items-center justify-center mb-3 shadow-md shadow-amber-500/30 group-hover:scale-105 transition-transform">
              <Trophy size={20} />
            </div>
            <h3 className="font-bold text-base text-zinc-900 dark:text-zinc-100 group-hover:text-amber-500 transition-colors">
              Practice MCQ Quizzes
            </h3>
            <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-1.5 leading-relaxed">
              5 high-yield NEET practice questions per subject with instant feedback and NCERT solutions.
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-zinc-200/60 dark:border-zinc-800/80 flex items-center justify-between text-xs font-bold text-amber-600 dark:text-amber-400">
            <span>Start Practice Drill</span>
            <ArrowRight size={14} className="group-hover:translate-x-1 transition-transform" />
          </div>
        </div>
      </div>

      {/* Subject Switcher & Search Bar */}
      <div className="space-y-4">
        {/* Subject Filter Pills */}
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          <span className="text-xs font-bold uppercase text-zinc-400 mr-1 hidden sm:inline">Subject:</span>
          {[
            { id: 'all', label: 'All Subjects', count: courses.length },
            { id: 'Physics', label: 'Physics', count: courses.filter(c => (c.category || '').toLowerCase() === 'physics').length, icon: Zap },
            { id: 'Chemistry', label: 'Chemistry', count: courses.filter(c => (c.category || '').toLowerCase() === 'chemistry').length, icon: FlaskConical },
            { id: 'Biology', label: 'Biology', count: courses.filter(c => (c.category || '').toLowerCase() === 'biology').length, icon: Dna },
          ].map(sub => {
            const Icon = sub.icon;
            const active = selectedSubject.toLowerCase() === sub.id.toLowerCase();
            return (
              <button
                key={sub.id}
                onClick={() => setSelectedSubject(sub.id)}
                className={`flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold transition-all shadow-sm ${
                  active
                    ? 'bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900'
                    : 'bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-50 dark:hover:bg-zinc-800'
                }`}
              >
                {Icon && <Icon size={13} />}
                <span>{sub.label}</span>
                <span className="text-[10px] opacity-60">({sub.count})</span>
              </button>
            );
          })}
        </div>

        {/* Search & Level Filter Bar */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-zinc-400" />
            <input
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search Physics, Chemistry, Biology, Units or Topics (e.g. Optics, Thermodynamics, Genetics, Chemical Bonding)..."
              className="w-full pl-11 pr-4 py-3 border border-zinc-200 dark:border-zinc-800 rounded-2xl text-sm bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-100 placeholder-zinc-400 focus:outline-none focus:ring-2 focus:ring-emerald-500 shadow-sm transition-all"
            />
          </div>

          <div className="flex gap-2 overflow-x-auto pb-1 sm:pb-0">
          {['all', 'beginner', 'intermediate', 'advanced'].map(d => (
            <button
              key={d}
              onClick={() => setDifficulty(d)}
              className={`px-4 py-2.5 rounded-2xl text-xs sm:text-sm font-bold capitalize whitespace-nowrap transition-all shadow-sm cursor-pointer ${
                difficulty === d
                  ? 'bg-emerald-600 text-white shadow-emerald-600/20'
                  : 'bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 text-zinc-700 dark:text-zinc-300 hover:bg-zinc-50 dark:hover:bg-zinc-800'
              }`}
            >
              {d === 'all' ? 'All Levels' : d}
            </button>
          ))}
          </div>
        </div>
      </div>

      {/* Course List */}
      {filtered.length === 0 ? (
        <EmptyState
          icon={BookOpen}
          title="No courses found"
          description="Try adjusting your search query or filter criteria to discover matching learning modules."
          actionText="Clear Filters"
          onAction={() => { setSearch(''); setDifficulty('all'); }}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((course, idx) => (
            <CourseCard key={course.id} course={course} index={idx} />
          ))}
        </div>
      )}
    </div>
  );
}
